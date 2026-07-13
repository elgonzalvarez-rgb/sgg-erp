from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    ForeignKey,
)

from sqlalchemy.orm import relationship

from app.database.database import Base


class RepuestoOT(Base):

    __tablename__ = "repuestos_ot"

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

    descripcion = Column(
        String,
    )

    cantidad = Column(
        Float,
        default=0,
    )

    precio = Column(
        Float,
        default=0,
    )

    total = Column(
        Float,
        default=0,
    )

    orden = relationship(
        "OrdenTrabajo",
        back_populates="repuestos",
    )