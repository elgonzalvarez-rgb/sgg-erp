from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    ForeignKey,
)

from sqlalchemy.orm import relationship

from app.database.database import Base


class OrdenTrabajo(Base):

    __tablename__ = "ordenes_trabajo"

    # =====================================================
    # IDENTIFICACIÓN
    # =====================================================

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    numero_ot = Column(
        String(30),
        unique=True,
        nullable=False,
        index=True,
    )

    # =====================================================
    # RELACIONES
    # =====================================================

    cliente_id = Column(
        Integer,
        ForeignKey("clientes.id"),
        nullable=False,
        index=True,
    )

    vehiculo_id = Column(
        Integer,
        ForeignKey("vehiculos.id"),
        nullable=False,
        index=True,
    )

    mecanico_id = Column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=True,
        index=True,
    )

    # =====================================================
    # INFORMACIÓN GENERAL
    # =====================================================

    fecha_ingreso = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    fecha_salida = Column(
        DateTime,
        nullable=True,
    )

    kilometraje = Column(
        Integer,
        nullable=True,
    )

    combustible = Column(
        String(30),
        nullable=True,
    )

    descripcion = Column(
        String(1000),
        nullable=True,
    )

    diagnostico = Column(
        String(2000),
        nullable=True,
    )

    observaciones = Column(
        String(2000),
        nullable=True,
    )

    prioridad = Column(
        String(30),
        default="Normal",
        nullable=False,
    )

    estado = Column(
        String(30),
        default="Recepción",
        nullable=False,
    )

    # =====================================================
    # TOTALES
    # =====================================================

    subtotal = Column(
        Float,
        default=0,
        nullable=False,
    )

    iva = Column(
        Float,
        default=0,
        nullable=False,
    )

    descuento = Column(
        Float,
        default=0,
        nullable=False,
    )

    total = Column(
        Float,
        default=0,
        nullable=False,
    )

    # =====================================================
    # AUDITORÍA
    # =====================================================

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    # =====================================================
    # RELACIONES
    # =====================================================

    cliente = relationship(
        "Cliente",
        back_populates="ordenes_trabajo",
    )

    vehiculo = relationship(
        "Vehiculo",
        back_populates="ordenes_trabajo",
    )

    mecanico = relationship(
        "Usuario",
        foreign_keys=[mecanico_id],
        back_populates="ordenes",
    )

    historial = relationship(
        "HistorialOT",
        back_populates="orden",
        cascade="all, delete-orphan",
    )

    repuestos = relationship(
        "RepuestoOT",
        back_populates="orden",
        cascade="all, delete-orphan",
    )

    mano_obra = relationship(
        "ManoObraOT",
        back_populates="orden",
        cascade="all, delete-orphan",
    )

    servicios = relationship(
        "ServicioOT",
        back_populates="orden",
        cascade="all, delete-orphan",
    )

    recepcion = relationship(
        "RecepcionOT",
        back_populates="orden",
        uselist=False,
        cascade="all, delete-orphan",
    )

    recepcion_inteligente = relationship(
        "Reception",
        primaryjoin="OrdenTrabajo.id == foreign(Reception.orden_trabajo_id)",
        uselist=False,
        viewonly=True,
    )

# Relación comercial agregada por Sprint 5.4.1.
OrdenTrabajo.cotizaciones = relationship(
    "Cotizacion",
    back_populates="orden",
    cascade="all, delete-orphan",
    order_by="Cotizacion.version",
)


def _presupuesto_estado(self):
    cotizaciones = list(getattr(self, "cotizaciones", []) or [])
    if not cotizaciones:
        return None
    latest = max(cotizaciones, key=lambda item: (getattr(item, "version", 0), getattr(item, "id", 0)))
    return getattr(latest, "estado", None)


OrdenTrabajo.presupuesto_estado = property(_presupuesto_estado)


def _modalidad_operacion(self):
    from app.core.client_policies import operation_mode

    return operation_mode(getattr(self, "cliente", None))


OrdenTrabajo.modalidad_operacion = property(_modalidad_operacion)


def _recepcion_id(self):
    reception = getattr(self, "recepcion_inteligente", None)
    return getattr(reception, "id", None)


OrdenTrabajo.recepcion_id = property(_recepcion_id)
