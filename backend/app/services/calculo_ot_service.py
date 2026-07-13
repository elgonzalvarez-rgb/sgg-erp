from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.orden_trabajo import OrdenTrabajo

from app.crud.repuesto_ot import RepuestoOTCRUD
from app.crud.mano_obra_ot import ManoObraOTCRUD
from app.crud.servicio_ot import ServicioOTCRUD


IVA = Decimal("0.19")


def recalcular_totales(
    db: Session,
    orden_id: int,
):

    orden = (
        db.query(OrdenTrabajo)
        .filter(
            OrdenTrabajo.id == orden_id
        )
        .first()
    )

    if not orden:
        return None

    total_repuestos = Decimal(
        str(
            RepuestoOTCRUD.total_repuestos(
                db,
                orden_id,
            )
        )
    )

    total_mano_obra = Decimal(
        str(
            ManoObraOTCRUD.total_mano_obra(
                db,
                orden_id,
            )
        )
    )

    total_servicios = Decimal(
        str(
            ServicioOTCRUD.total_servicios(
                db,
                orden_id,
            )
        )
    )

    subtotal = (
        total_repuestos
        + total_mano_obra
        + total_servicios
    )

    descuento = Decimal(
        str(
            orden.descuento or 0
        )
    )

    subtotal -= descuento

    if subtotal < 0:
        subtotal = Decimal("0")

    iva = subtotal * IVA

    total = subtotal + iva

    orden.total_repuestos = total_repuestos
    orden.total_mano_obra = total_mano_obra
    orden.total_servicios = total_servicios

    orden.subtotal = subtotal
    orden.iva = iva
    orden.total = total

    db.commit()
    db.refresh(orden)

    return orden