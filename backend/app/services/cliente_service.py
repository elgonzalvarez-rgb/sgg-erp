from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import (
    ConflictException,
    NotFoundException,
)
from app.models.cliente import Cliente
from app.schemas.cliente import ClienteCreate, ClienteUpdate


class ClienteService:
    def __init__(self, db: Session):
        self.db = db

    def listar(self):
        statement = (
            select(Cliente)
            .order_by(
                Cliente.activo.desc(),
                Cliente.nombre.asc(),
                Cliente.id.asc(),
            )
        )

        return list(
            self.db.scalars(statement).all()
        )

    def obtener(self, cliente_id: int) -> Cliente:
        cliente = self.db.get(
            Cliente,
            cliente_id,
        )

        if cliente is None:
            raise NotFoundException(
                "Cliente",
                cliente_id,
            )

        return cliente

    def crear(
        self,
        data: ClienteCreate,
    ) -> Cliente:
        rut = self._normalizar_rut(data.rut)

        existente = self.db.scalar(
            select(Cliente).where(
                Cliente.rut == rut
            )
        )

        if existente is not None:
            raise ConflictException(
                "Ya existe un cliente con ese RUT."
            )

        values = data.model_dump()
        values["rut"] = rut
        values["nombre"] = data.nombre.strip()

        cliente = Cliente(**values)

        self.db.add(cliente)
        self.db.commit()
        self.db.refresh(cliente)

        return cliente

    def actualizar(
        self,
        cliente_id: int,
        data: ClienteUpdate,
    ) -> Cliente:
        cliente = self.obtener(cliente_id)

        values = data.model_dump(
            exclude_unset=True,
        )

        if "rut" in values:
            rut = values["rut"]

            if rut is not None:
                rut = self._normalizar_rut(rut)

                existente = self.db.scalar(
                    select(Cliente).where(
                        Cliente.rut == rut,
                        Cliente.id != cliente_id,
                    )
                )

                if existente is not None:
                    raise ConflictException(
                        "Ya existe otro cliente con ese RUT."
                    )

                values["rut"] = rut

        if "nombre" in values:
            nombre = values["nombre"]

            if nombre is not None:
                values["nombre"] = nombre.strip()

        for field, value in values.items():
            setattr(
                cliente,
                field,
                value,
            )

        self.db.commit()
        self.db.refresh(cliente)

        return cliente

    def eliminar(
        self,
        cliente_id: int,
    ):
        cliente = self.obtener(cliente_id)
        cliente.activo = False

        self.db.commit()

        return {
            "success": True,
            "message": "Cliente desactivado correctamente.",
        }

    @staticmethod
    def _normalizar_rut(rut: str) -> str:
        normalized = rut.strip().upper()

        if not normalized:
            raise ValueError(
                "El RUT del cliente es obligatorio."
            )

        return normalized