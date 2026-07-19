from __future__ import annotations

from sqlalchemy import Select, and_, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.cliente import Cliente
from app.models.ejecucion_ot import EjecucionOT
from app.models.historial_ot import HistorialOT
from app.models.mano_obra_ot import ManoObraOT
from app.models.orden_trabajo import OrdenTrabajo
from app.models.repuesto_ot import RepuestoOT
from app.models.usuario import Usuario
from app.models.vehiculo import Vehiculo
from app.modules.security.models import Role


class WorkOrderRepository:
    MECHANIC_ROLE_CODE = "MECHANIC"

    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _summary_options():
        return (
            selectinload(OrdenTrabajo.cliente),
            selectinload(OrdenTrabajo.vehiculo),
            selectinload(OrdenTrabajo.mecanico),
            selectinload(OrdenTrabajo.cotizaciones),
            selectinload(OrdenTrabajo.recepcion_inteligente),
        )

    @staticmethod
    def _detail_options():
        return (
            *WorkOrderRepository._summary_options(),
            selectinload(OrdenTrabajo.historial).selectinload(HistorialOT.usuario),
            selectinload(OrdenTrabajo.mano_obra).selectinload(ManoObraOT.mecanico),
            selectinload(OrdenTrabajo.repuestos),
        )

    def list(
        self,
        *,
        query: str | None = None,
        status: str | None = None,
        priority: str | None = None,
        mechanic_id: int | None = None,
        limit: int = 100,
        offset: int = 0,
        visible_mechanic_id: int | None = None,
    ) -> list[OrdenTrabajo]:
        stmt: Select = select(OrdenTrabajo).options(*self._summary_options())

        if query:
            pattern = f"%{query.strip()}%"
            stmt = (
                stmt.join(Cliente, Cliente.id == OrdenTrabajo.cliente_id)
                .join(Vehiculo, Vehiculo.id == OrdenTrabajo.vehiculo_id)
                .where(
                    or_(
                        OrdenTrabajo.numero_ot.ilike(pattern),
                        Cliente.nombre.ilike(pattern),
                        Vehiculo.patente.ilike(pattern),
                        Vehiculo.marca.ilike(pattern),
                        Vehiculo.modelo.ilike(pattern),
                    )
                )
            )

        if status:
            stmt = stmt.where(OrdenTrabajo.estado == status)

        if priority:
            stmt = stmt.where(OrdenTrabajo.prioridad == priority)

        if mechanic_id is not None:
            stmt = stmt.where(OrdenTrabajo.mecanico_id == mechanic_id)

        if visible_mechanic_id is not None:
            stmt = stmt.where(
                or_(
                    OrdenTrabajo.mecanico_id == visible_mechanic_id,
                    and_(
                        OrdenTrabajo.mecanico_id.is_(None),
                        OrdenTrabajo.estado.notin_(("Entregada", "Cancelada")),
                    ),
                )
            )

        stmt = (
            stmt.order_by(
                OrdenTrabajo.fecha_ingreso.desc(),
                OrdenTrabajo.id.desc(),
            )
            .limit(limit)
            .offset(offset)
        )

        return list(self.db.scalars(stmt).unique().all())

    def get(self, work_order_id: int) -> OrdenTrabajo | None:
        stmt = (
            select(OrdenTrabajo)
            .options(*self._detail_options())
            .where(OrdenTrabajo.id == work_order_id)
        )
        return self.db.scalar(stmt)

    def get_for_claim(self, work_order_id: int) -> OrdenTrabajo | None:
        stmt = (
            select(OrdenTrabajo)
            .options(*self._detail_options())
            .where(OrdenTrabajo.id == work_order_id)
            .with_for_update()
        )
        return self.db.scalar(stmt)

    def get_user(self, user_id: int) -> Usuario | None:
        return self.db.get(Usuario, user_id)

    def get_available_mechanic(self, user_id: int) -> Usuario | None:
        stmt = (
            select(Usuario)
            .join(Role, Role.id == Usuario.role_id)
            .where(
                Usuario.id == user_id,
                Usuario.activo.is_(True),
                Role.active.is_(True),
                Role.code == self.MECHANIC_ROLE_CODE,
            )
        )
        return self.db.scalar(stmt)

    def list_mechanics(self) -> list[Usuario]:
        stmt = (
            select(Usuario)
            .join(Role, Role.id == Usuario.role_id)
            .where(
                Usuario.activo.is_(True),
                Role.active.is_(True),
                Role.code == self.MECHANIC_ROLE_CODE,
            )
            .order_by(Usuario.nombre, Usuario.id)
        )
        return list(self.db.scalars(stmt).all())

    def add_history(self, history: HistorialOT) -> None:
        self.db.add(history)

    def add_labor(self, item: ManoObraOT) -> None:
        self.db.add(item)

    def get_labor(self, item_id: int) -> ManoObraOT | None:
        return self.db.get(ManoObraOT, item_id)

    def add_part(self, item: RepuestoOT) -> None:
        self.db.add(item)

    def get_part(self, item_id: int) -> RepuestoOT | None:
        return self.db.get(RepuestoOT, item_id)

    def delete(self, entity) -> None:
        self.db.delete(entity)


    def list_execution_sessions(self, work_order_id: int):
        stmt = (
            select(EjecucionOT)
            .options(
                selectinload(EjecucionOT.mecanico),
                selectinload(EjecucionOT.iniciado_por),
            )
            .where(EjecucionOT.orden_id == work_order_id)
            .order_by(EjecucionOT.id.desc())
        )
        return list(self.db.scalars(stmt).all())

    def get_active_execution(self, work_order_id: int):
        stmt = (
            select(EjecucionOT)
            .options(
                selectinload(EjecucionOT.mecanico),
                selectinload(EjecucionOT.iniciado_por),
            )
            .where(
                EjecucionOT.orden_id == work_order_id,
                EjecucionOT.estado.in_(("EN_CURSO", "PAUSADA")),
            )
            .order_by(EjecucionOT.id.desc())
        )
        return self.db.scalar(stmt)

    def add_execution(self, execution: EjecucionOT) -> None:
        self.db.add(execution)

    def refresh(self, work_order: OrdenTrabajo) -> OrdenTrabajo:
        self.db.refresh(work_order)
        return self.get(work_order.id) or work_order
