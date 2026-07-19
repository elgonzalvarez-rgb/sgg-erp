from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Integer, Numeric, String, Text
from app.database.database import Base


class ConfiguracionEmpresa(Base):
    __tablename__ = "configuracion_empresa"

    id = Column(Integer, primary_key=True, index=True)
    razon_social = Column(String(180), nullable=False, default="Mantenimientos GG SpA")
    nombre_fantasia = Column(String(180), nullable=False, default="SGG")
    rut = Column(String(20), nullable=True)
    giro = Column(String(220), nullable=True)
    direccion = Column(String(250), nullable=True)
    comuna = Column(String(120), nullable=True)
    ciudad = Column(String(120), nullable=True)
    region = Column(String(120), nullable=True)
    telefono = Column(String(40), nullable=True)
    correo = Column(String(180), nullable=True)
    sitio_web = Column(String(180), nullable=True, default="www.mantenimientosgg.cl")
    logo_url = Column(Text, nullable=True)
    color_primario = Column(String(20), nullable=False, default="#145DA0")
    moneda = Column(String(10), nullable=False, default="CLP")
    zona_horaria = Column(String(80), nullable=False, default="America/Santiago")
    tasa_iva = Column(Numeric(5, 2), nullable=False, default=19.00)
    folio_ot_prefijo = Column(String(20), nullable=False, default="OT")
    folio_recepcion_prefijo = Column(String(20), nullable=False, default="REC")
    permite_stock_negativo = Column(Boolean, nullable=False, default=False)
    exige_evidencia_cierre = Column(Boolean, nullable=False, default=True)
    activo = Column(Boolean, nullable=False, default=True)
    creado_en = Column(DateTime, nullable=False, default=datetime.utcnow)
    actualizado_en = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)


class Sucursal(Base):
    __tablename__ = "sucursales"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(30), nullable=False, unique=True, index=True)
    nombre = Column(String(150), nullable=False)
    direccion = Column(String(250), nullable=True)
    comuna = Column(String(120), nullable=True)
    ciudad = Column(String(120), nullable=True)
    telefono = Column(String(40), nullable=True)
    correo = Column(String(180), nullable=True)
    es_principal = Column(Boolean, nullable=False, default=False)
    activa = Column(Boolean, nullable=False, default=True)
    creado_en = Column(DateTime, nullable=False, default=datetime.utcnow)
    actualizado_en = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
