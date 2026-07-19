from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import relationship
from app.database.database import Base

class Repuesto(Base):
    __tablename__ = "repuestos"
    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(50), unique=True, nullable=False, index=True)
    nombre = Column(String(200), nullable=False, index=True)
    descripcion = Column(String(500), nullable=True)
    categoria = Column(String(100), nullable=True, index=True)
    marca = Column(String(100), nullable=True)
    proveedor = Column(String(200), nullable=True)
    unidad = Column(String(30), nullable=True, default="UN")
    costo = Column(Float, nullable=False, default=0)
    precio = Column(Float, nullable=False, default=0)
    stock = Column(Float, nullable=False, default=0)
    stock_minimo = Column(Float, nullable=False, default=0)
    stock_maximo = Column(Float, nullable=True)
    ubicacion = Column(String(120), nullable=True)
    compatibilidad = Column(Text, nullable=True)
    lote_serie = Column(String(120), nullable=True)
    activo = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    movimientos = relationship("MovimientoInventario", back_populates="repuesto", cascade="all, delete-orphan")
