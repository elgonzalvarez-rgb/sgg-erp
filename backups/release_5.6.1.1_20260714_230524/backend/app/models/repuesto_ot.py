from sqlalchemy import Column, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database.database import Base


class RepuestoOT(Base):
    __tablename__ = "repuestos_ot"

    id = Column(Integer, primary_key=True, index=True)
    orden_id = Column(Integer, ForeignKey("ordenes_trabajo.id"), nullable=False)
    repuesto_id = Column(Integer, ForeignKey("repuestos.id", ondelete="SET NULL"), nullable=True, index=True)
    descripcion = Column(String, nullable=True)
    cantidad = Column(Float, default=0)
    precio = Column(Float, default=0)
    total = Column(Float, default=0)

    orden = relationship("OrdenTrabajo", back_populates="repuestos")
    repuesto_inventario = relationship("Repuesto")
