from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    ForeignKey,
)

from sqlalchemy.orm import relationship

from app.database.database import Base

class ServicioOT(Base):
    __tablename__ = "servicios_ot"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    orden_id = Column(
        Integer,
        ForeignKey("ordenes_trabajo.id", ondelete="CASCADE"),
        nullable=False,
    )

    descripcion = Column(
        String(200),
        nullable=False,
    )

    cantidad = Column(
        Float,
        default=1,
        nullable=False,
    )

    valor_unitario = Column(
        Float,
        default=0,
        nullable=False,
    )

    subtotal = Column(
        Float,
        default=0,
        nullable=False,
    )

    orden = relationship(
        "OrdenTrabajo",
        back_populates="servicios",
    )