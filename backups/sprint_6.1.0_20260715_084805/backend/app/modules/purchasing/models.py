from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database.database import Base


class Supplier(Base):
    __tablename__ = "proveedores"

    id = Column(Integer, primary_key=True, index=True)
    rut = Column(String(20), nullable=False, unique=True, index=True)
    razon_social = Column(String(200), nullable=False, index=True)
    nombre_fantasia = Column(String(200), nullable=True)
    giro = Column(String(200), nullable=True)
    contacto = Column(String(150), nullable=True)
    telefono = Column(String(40), nullable=True)
    email = Column(String(200), nullable=True)
    sitio_web = Column(String(250), nullable=True)
    direccion = Column(String(300), nullable=True)
    comuna = Column(String(100), nullable=True)
    ciudad = Column(String(100), nullable=True)
    region = Column(String(100), nullable=True)
    banco = Column(String(120), nullable=True)
    tipo_cuenta = Column(String(80), nullable=True)
    numero_cuenta = Column(String(100), nullable=True)
    condicion_pago = Column(String(120), nullable=True)
    dias_credito = Column(Integer, nullable=False, default=0)
    plazo_entrega_dias = Column(Integer, nullable=False, default=0)
    observaciones = Column(Text, nullable=True)
    activo = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    catalogo = relationship(
        "SupplierPart",
        back_populates="proveedor",
        cascade="all, delete-orphan",
    )


class SupplierPart(Base):
    __tablename__ = "proveedor_repuestos"
    __table_args__ = (
        UniqueConstraint(
            "proveedor_id",
            "repuesto_id",
            name="uq_proveedor_repuesto",
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    proveedor_id = Column(
        Integer,
        ForeignKey("proveedores.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    repuesto_id = Column(
        Integer,
        ForeignKey("repuestos.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    codigo_proveedor = Column(String(100), nullable=True)
    precio_ultimo = Column(Float, nullable=False, default=0)
    plazo_entrega_dias = Column(Integer, nullable=False, default=0)
    compra_minima = Column(Float, nullable=False, default=1)
    es_preferido = Column(Boolean, nullable=False, default=False)
    observaciones = Column(Text, nullable=True)
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    proveedor = relationship("Supplier", back_populates="catalogo")
    repuesto = relationship("Repuesto")


class PurchaseOrder(Base):
    __tablename__ = "ordenes_compra"

    id = Column(Integer, primary_key=True, index=True)
    numero = Column(String(30), nullable=False, unique=True, index=True)
    proveedor_id = Column(
        Integer,
        ForeignKey("proveedores.id"),
        nullable=False,
        index=True,
    )
    estado = Column(String(30), nullable=False, default="BORRADOR", index=True)
    fecha_emision = Column(DateTime, nullable=False, default=datetime.utcnow)
    fecha_entrega_estimada = Column(DateTime, nullable=True)
    moneda = Column(String(10), nullable=False, default="CLP")
    observaciones = Column(Text, nullable=True)
    subtotal = Column(Float, nullable=False, default=0)
    descuento = Column(Float, nullable=False, default=0)
    iva = Column(Float, nullable=False, default=0)
    total = Column(Float, nullable=False, default=0)
    created_by_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    proveedor = relationship("Supplier")
    created_by = relationship("Usuario")
    items = relationship(
        "PurchaseOrderItem",
        back_populates="orden",
        cascade="all, delete-orphan",
        order_by="PurchaseOrderItem.id",
    )


class PurchaseOrderItem(Base):
    __tablename__ = "orden_compra_items"

    id = Column(Integer, primary_key=True, index=True)
    orden_compra_id = Column(
        Integer,
        ForeignKey("ordenes_compra.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    repuesto_id = Column(
        Integer,
        ForeignKey("repuestos.id"),
        nullable=False,
        index=True,
    )
    descripcion = Column(String(300), nullable=False)
    cantidad = Column(Float, nullable=False, default=1)
    precio_unitario = Column(Float, nullable=False, default=0)
    descuento = Column(Float, nullable=False, default=0)
    total = Column(Float, nullable=False, default=0)

    orden = relationship("PurchaseOrder", back_populates="items")
    repuesto = relationship("Repuesto")
