from sqlalchemy import (
    Column,
    Integer,
    Float,
    ForeignKey,
    String,
)

from sqlalchemy.orm import relationship

from app.database.database import Base


class ManoObraOT(Base):

    __tablename__ = "mano_obra_ot"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    orden_id = Column(
        Integer,
        ForeignKey("ordenes_trabajo.id"),
        nullable=False,
    )

    mecanico_id = Column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=False,
    )

    descripcion = Column(
        String(250),
        nullable=False,
    )

    horas = Column(
        Float,
        default=0,
    )

    valor_hora = Column(
        Float,
        default=0,
    )

    subtotal = Column(
        Float,
        default=0,
    )

    orden = relationship(
        "OrdenTrabajo",
        back_populates="mano_obra"
    )

    mecanico = relationship(
        "Usuario"
    )