from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import (
    ConflictException,
    NotFoundException,
)
from app.models.cliente import Cliente
from app.schemas.cliente import (
    ClienteCreate,
    ClienteUpdate,
)


class ClienteService:
    def __init__(
        self,
        db: Session,
    ):
        self.db = db

    def listar(self):
        return list(
            self.db.scalars(
                select(Cliente).order_by(
                    Cliente.nombre
                )
            ).all()
        )

    def obtener(
        self,
        cliente_id: int,
    ):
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

    @staticmethod
    def _normalize_rut(
        rut: str,
    ) -> str:
        return rut.strip().upper()

    def _rut_exists(
        self,
        rut: str,
        *,
        exclude_id: int | None = None,
    ) -> bool:
        statement = select(
            Cliente.id
        ).where(
            Cliente.rut == rut
        )

        if exclude_id is not None:
            statement = statement.where(
                Cliente.id != exclude_id
            )

        return (
            self.db.scalar(statement)
            is not None
        )

    def crear(
        self,
        data: ClienteCreate,
    ):
        rut = self._normalize_rut(
            data.rut
        )

        if self._rut_exists(rut):
            raise ConflictException(
                "Ya existe un cliente "
                "con ese RUT."
            )

        values = data.model_dump()
        values["rut"] = rut

        cliente = Cliente(**values)
        self.db.add(cliente)
        self.db.commit()
        self.db.refresh(cliente)

        return cliente

    def actualizar(
        self,
        cliente_id: int,
        data: ClienteUpdate,
    ):
        cliente = self.obtener(
            cliente_id
        )
        values = data.model_dump(
            exclude_unset=True
        )

        if "rut" in values:
            new_rut = values["rut"]

            if new_rut:
                new_rut = (
                    self._normalize_rut(
                        new_rut
                    )
                )

                if self._rut_exists(
                    new_rut,
                    exclude_id=cliente_id,
                ):
                    raise ConflictException(
                        "Ya existe otro cliente "
                        "con ese RUT."
                    )

            values["rut"] = new_rut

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
        cliente = self.obtener(
            cliente_id
        )
        cliente.activo = False
        self.db.commit()

        return {
            "success": True,
        }
