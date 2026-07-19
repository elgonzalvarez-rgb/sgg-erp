from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database.database import Base


class MovimientoInventario(Base):
    __tablename__ = "movimientos_inventario"

    id = Column(Integer, primary_key=True, index=True)
    repuesto_id = Column(Integer, ForeignKey("repuestos.id", ondelete="CASCADE"), nullable=False, index=True)
    orden_id = Column(Integer, ForeignKey("ordenes_trabajo.id", ondelete="SET NULL"), nullable=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=True, index=True)
    tipo = Column(String(20), nullable=False, index=True)
    cantidad = Column(Float, nullable=False)
    stock_anterior = Column(Float, nullable=False)
    stock_nuevo = Column(Float, nullable=False)
    costo_unitario = Column(Float, nullable=False, default=0)
    motivo = Column(String(500), nullable=True)
    referencia = Column(String(120), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)

    repuesto = relationship("Repuesto", back_populates="movimientos")
    orden = relationship("OrdenTrabajo")
    usuario = relationship("Usuario")
