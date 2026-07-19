from sqlalchemy import Boolean, Column, Date, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from app.database.database import Base

class Vehiculo(Base):
    __tablename__ = "vehiculos"
    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=False, index=True)
    patente = Column(String(15), unique=True, nullable=False, index=True)
    marca = Column(String(100), nullable=False)
    modelo = Column(String(100), nullable=False)
    anio = Column(Integer, nullable=True)
    color = Column(String(50), nullable=True)
    vin = Column(String(50), nullable=True, unique=True, index=True)
    motor = Column(String(100), nullable=True)
    kilometraje = Column(Integer, default=0, nullable=False)
    tipo_vehiculo = Column(String(80), nullable=True)
    combustible = Column(String(50), nullable=True)
    observaciones = Column(Text, nullable=True)
    ubicacion_equipo = Column(String(250), nullable=True)
    direccion_equipo = Column(String(250), nullable=True)
    contacto_responsable = Column(String(150), nullable=True)
    fecha_instalacion = Column(Date, nullable=True)
    fecha_ultima_visita = Column(Date, nullable=True)
    frecuencia_meses = Column(Integer, nullable=False, default=6)
    proxima_visita = Column(Date, nullable=True, index=True)
    activo = Column(Boolean, nullable=False, default=True)
    cliente = relationship("Cliente", back_populates="vehiculos")
    ordenes_trabajo = relationship("OrdenTrabajo", back_populates="vehiculo", cascade="all, delete-orphan")
