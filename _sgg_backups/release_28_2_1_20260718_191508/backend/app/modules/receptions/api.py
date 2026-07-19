from pathlib import Path
from uuid import uuid4
import base64
import binascii

from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.usuario import Usuario
from app.modules.receptions.constants import ReceptionPriority, ReceptionStatus
from app.modules.receptions.schemas import (
    ReceptionCancel,
    ReceptionCreate,
    ReceptionListItem,
    ReceptionRead,
    ReceptionPhotoRead,
    ReceptionPhotoCreate,
)
from app.modules.receptions.models import ReceptionPhoto
from app.core.exceptions import BadRequestException, NotFoundException
from app.modules.receptions.service import ReceptionService
from app.modules.security.dependencies import require_permissions

router = APIRouter(prefix="/receptions", tags=["Recepción Inteligente"])
UPLOAD_ROOT = Path(__file__).resolve().parents[3] / "uploads" / "receptions"
ALLOWED_IMAGE_TYPES = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}


def _ensure_photo_access(reception, current_user: Usuario, *, write: bool = False):
    role = getattr(getattr(current_user, "role", None), "code", None)
    if role != "TECNICO":
        return
    order = reception.orden_trabajo
    if order is None or order.mecanico_id != current_user.id:
        message = "Debes tomar esta recepción antes de agregar evidencia fotográfica." if write else "No tienes acceso a esta recepción."
        raise BadRequestException(message)


def _photo_payload(photo: ReceptionPhoto) -> dict:
    return {
        "id": photo.id,
        "reception_id": photo.reception_id,
        "original_name": photo.original_name,
        "content_type": photo.content_type,
        "caption": photo.caption,
        "stage": photo.stage,
        "created_at": photo.created_at,
        "url": f"/api/receptions/{photo.reception_id}/photos/{photo.id}/file",
    }


@router.get("/", response_model=list[ReceptionListItem])
def list_receptions(
    q: str | None = Query(default=None, max_length=120),
    reception_status: ReceptionStatus | None = Query(default=None, alias="status"),
    priority: ReceptionPriority | None = Query(default=None),
    client_id: int | None = Query(default=None, gt=0),
    vehicle_id: int | None = Query(default=None, gt=0),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("receptions.view")),
):
    return ReceptionService(db).list(
        query=q,
        status=reception_status.value if reception_status else None,
        priority=priority.value if priority else None,
        client_id=client_id,
        vehicle_id=vehicle_id,
        limit=limit,
        offset=offset,
    )


@router.get("/{reception_id}", response_model=ReceptionRead)
def get_reception(
    reception_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("receptions.view")),
):
    return ReceptionService(db).get(reception_id)


@router.post("/", response_model=ReceptionRead, status_code=status.HTTP_201_CREATED)
def create_reception(
    data: ReceptionCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("receptions.manage", "receptions.create", require_all=False)
    ),
):
    return ReceptionService(db).create(data, current_user)


@router.post("/{reception_id}/generate-work-order", response_model=ReceptionRead)
def generate_work_order(
    reception_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("receptions.manage", "work_orders.create")),
):
    return ReceptionService(db).generate_work_order(reception_id)


@router.post("/{reception_id}/cancel", response_model=ReceptionRead)
def cancel_reception(
    reception_id: int,
    data: ReceptionCancel,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permissions("receptions.cancel")),
):
    return ReceptionService(db).cancel(reception_id, data, current_user)


@router.get("/{reception_id}/photos", response_model=list[ReceptionPhotoRead])
def list_photos(
    reception_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permissions("work_orders.view")),
):
    reception = ReceptionService(db).get(reception_id)
    _ensure_photo_access(reception, current_user)
    return [_photo_payload(photo) for photo in reception.fotos]


@router.post("/{reception_id}/photos", response_model=ReceptionPhotoRead, status_code=status.HTTP_201_CREATED)
def upload_photo(
    reception_id: int,
    data: ReceptionPhotoCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permissions("work_orders.update")),
):
    reception = ReceptionService(db).get(reception_id)
    _ensure_photo_access(reception, current_user, write=True)
    extension = ALLOWED_IMAGE_TYPES.get(data.content_type or "")
    if extension is None:
        raise BadRequestException("Solo se permiten fotografías JPG, PNG o WEBP.")
    try:
        content = base64.b64decode(data.data_base64, validate=True)
    except (binascii.Error, ValueError):
        raise BadRequestException("La fotografía recibida no es válida.")
    if not content or len(content) > 10 * 1024 * 1024:
        raise BadRequestException("La fotografía debe pesar entre 1 byte y 10 MB.")
    signatures = {
        ".jpg": (b"\xff\xd8\xff",),
        ".png": (b"\x89PNG\r\n\x1a\n",),
        ".webp": (b"RIFF",),
    }
    valid = any(content.startswith(signature) for signature in signatures.get(extension, ()))
    if extension == ".webp":
        valid = valid and len(content) >= 12 and content[8:12] == b"WEBP"
    if not valid:
        raise BadRequestException("El contenido real de la fotografía no coincide con su tipo declarado.")
    folder = UPLOAD_ROOT / str(reception_id)
    folder.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid4().hex}{extension}"
    (folder / filename).write_bytes(content)
    record = ReceptionPhoto(
        reception_id=reception_id,
        filename=filename,
        original_name=data.filename,
        content_type=data.content_type,
        caption=(data.caption or "").strip() or None,
        stage=data.stage,
        created_by_id=current_user.id,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return _photo_payload(record)


@router.get("/{reception_id}/photos/{photo_id}/file")
def get_photo_file(
    reception_id: int,
    photo_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permissions("work_orders.view")),
):
    reception = ReceptionService(db).get(reception_id)
    _ensure_photo_access(reception, current_user)
    record = db.get(ReceptionPhoto, photo_id)
    if record is None or record.reception_id != reception_id:
        raise NotFoundException("Fotografía", photo_id)
    path = UPLOAD_ROOT / str(reception_id) / record.filename
    if not path.is_file():
        raise NotFoundException("Archivo fotográfico", photo_id)
    return FileResponse(path, media_type=record.content_type, filename=record.original_name or record.filename)
