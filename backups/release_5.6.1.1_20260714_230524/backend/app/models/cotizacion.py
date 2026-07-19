from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.database.database import Base


class Cotizacion(Base):
    __tablename__ = "cotizaciones"

    id = Column(Integer, primary_key=True, index=True)
    numero = Column(String(30), unique=True, nullable=False, index=True)
    orden_id = Column(
        Integer,
        ForeignKey("ordenes_trabajo.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    version = Column(Integer, nullable=False, default=1)
    estado = Column(String(30), nullable=False, default="BORRADOR", index=True)
    observaciones = Column(Text, nullable=True)

    subtotal = Column(Float, nullable=False, default=0)
    descuento = Column(Float, nullable=False, default=0)
    iva = Column(Float, nullable=False, default=0)
    total = Column(Float, nullable=False, default=0)

    enviada_en = Column(DateTime, nullable=True)
    aprobada_en = Column(DateTime, nullable=True)
    rechazada_en = Column(DateTime, nullable=True)
    motivo_rechazo = Column(Text, nullable=True)

    created_by_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    orden = relationship("OrdenTrabajo", back_populates="cotizaciones")
    created_by = relationship("Usuario")
    items = relationship(
        "CotizacionItem",
        back_populates="cotizacion",
        cascade="all, delete-orphan",
        order_by="CotizacionItem.id",
    )


class CotizacionItem(Base):
    __tablename__ = "cotizacion_items"

    id = Column(Integer, primary_key=True, index=True)
    cotizacion_id = Column(
        Integer,
        ForeignKey("cotizaciones.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    tipo = Column(String(20), nullable=False, index=True)
    descripcion = Column(String(500), nullable=False)
    cantidad = Column(Float, nullable=False, default=1)
    precio_unitario = Column(Float, nullable=False, default=0)
    descuento = Column(Float, nullable=False, default=0)
    total = Column(Float, nullable=False, default=0)
    origen_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    cotizacion = relationship("Cotizacion", back_populates="items")
