from sqlalchemy import Select, func, or_, select, text
from sqlalchemy.orm import Session, selectinload

from app.models.cliente import Cliente
from app.models.orden_trabajo import OrdenTrabajo
from app.models.vehiculo import Vehiculo
from app.modules.receptions.models import Reception


class ReceptionRepository:
    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _options():
        return (
            selectinload(Reception.checklist),
            selectinload(Reception.accesorios),
            selectinload(Reception.fotos),
        )

    def next_reception_number(self) -> str:
        value = self.db.execute(text("SELECT nextval('sgg_reception_number_seq')")).scalar_one()
        return f"REC-{value:06d}"

    def next_work_order_number(self) -> str:
        value = self.db.execute(text("SELECT nextval('sgg_work_order_number_seq')")).scalar_one()
        return f"OT-{value:06d}"

    def get(self, reception_id: int) -> Reception | None:
        stmt = select(Reception).options(*self._options()).where(Reception.id == reception_id)
        return self.db.scalar(stmt)

    def list(
        self,
        *,
        query: str | None = None,
        status: str | None = None,
        priority: str | None = None,
        client_id: int | None = None,
        vehicle_id: int | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Reception]:
        stmt: Select = select(Reception).options(*self._options())
        if query:
            pattern = f"%{query.strip()}%"
            stmt = stmt.join(Cliente, Cliente.id == Reception.cliente_id).join(
                Vehiculo, Vehiculo.id == Reception.vehiculo_id
            ).where(
                or_(
                    Reception.numero.ilike(pattern),
                    Cliente.nombre.ilike(pattern),
                    Vehiculo.patente.ilike(pattern),
                )
            )
        if status:
            stmt = stmt.where(Reception.estado == status)
        if priority:
            stmt = stmt.where(Reception.prioridad == priority)
        if client_id:
            stmt = stmt.where(Reception.cliente_id == client_id)
        if vehicle_id:
            stmt = stmt.where(Reception.vehiculo_id == vehicle_id)
        stmt = stmt.order_by(Reception.fecha_recepcion.desc(), Reception.id.desc()).limit(limit).offset(offset)
        return list(self.db.scalars(stmt).unique().all())

    def get_client(self, client_id: int) -> Cliente | None:
        return self.db.get(Cliente, client_id)

    def get_vehicle(self, vehicle_id: int) -> Vehiculo | None:
        return self.db.get(Vehiculo, vehicle_id)

    def add(self, reception: Reception) -> Reception:
        self.db.add(reception)
        self.db.flush()
        return reception

    def add_work_order(self, work_order: OrdenTrabajo) -> OrdenTrabajo:
        self.db.add(work_order)
        self.db.flush()
        return work_order

    def refresh(self, reception: Reception) -> Reception:
        self.db.refresh(reception)
        return self.get(reception.id) or reception

    def count_active_for_vehicle(self, vehicle_id: int) -> int:
        stmt = select(func.count(Reception.id)).where(
            Reception.vehiculo_id == vehicle_id,
            Reception.estado.in_(["BORRADOR", "RECIBIDA"]),
        )
        return int(self.db.scalar(stmt) or 0)
