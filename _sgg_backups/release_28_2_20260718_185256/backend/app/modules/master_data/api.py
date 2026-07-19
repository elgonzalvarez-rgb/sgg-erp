from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.usuario import Usuario
from app.modules.master_data.service import MasterDataImportService
from app.modules.security.dependencies import require_permissions

router = APIRouter(prefix="/master-data", tags=["Datos Maestros 5.6.1"])


@router.get("/template")
def template(
    _: Usuario = Depends(require_permissions("inventory.view")),
):
    path = (
        Path(__file__).resolve().parents[2]
        / "assets"
        / "imports"
        / "PLANTILLA_IMPORTACION_SGG.xlsx"
    )
    return FileResponse(
        path,
        filename="PLANTILLA_IMPORTACION_SGG.xlsx",
        media_type=(
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        ),
    )


@router.post("/import")
async def import_data(
    file: UploadFile = File(...),
    mode: str = Form("OMITIR"),
    dry_run: bool = Form(True),
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("settings.manage")),
):
    if not file.filename.lower().endswith(".xlsx"):
        raise ValueError("Solo se aceptan archivos .xlsx")
    return MasterDataImportService(db).process(
        await file.read(),
        mode.upper(),
        dry_run,
    )
