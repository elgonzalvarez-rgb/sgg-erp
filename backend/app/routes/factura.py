from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import status
from sqlalchemy.orm import Session

from app.database.database import get_db

from app.schemas.factura import (
    FacturaCreate,
    FacturaRead,
    FacturaUpdate,
)

from app.services.factura_service import FacturaService

router = APIRouter(
    prefix="/facturas",
    tags=["Facturas"],
)


@router.get(
    "/",
    response_model=list[FacturaRead],
)
def listar(
    db: Session = Depends(get_db),
):
    service = FacturaService(db)
    return service.listar()


@router.get(
    "/{factura_id}",
    response_model=FacturaRead,
)
def obtener(
    factura_id: int,
    db: Session = Depends(get_db),
):

    service = FacturaService(db)

    factura = service.obtener(factura_id)

    if factura is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Factura no encontrada.",
        )

    return factura


@router.post(
    "/",
    response_model=FacturaRead,
    status_code=status.HTTP_201_CREATED,
)
def crear(
    data: FacturaCreate,
    db: Session = Depends(get_db),
):

    service = FacturaService(db)

    return service.crear(data)


@router.put(
    "/{factura_id}",
    response_model=FacturaRead,
)
def actualizar(
    factura_id: int,
    data: FacturaUpdate,
    db: Session = Depends(get_db),
):

    service = FacturaService(db)

    try:

        return service.actualizar(
            factura_id,
            data,
        )

    except ValueError as e:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


@router.delete(
    "/{factura_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def eliminar(
    factura_id: int,
    db: Session = Depends(get_db),
):

    service = FacturaService(db)

    try:

        service.eliminar(factura_id)

        return None

    except ValueError as e:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )