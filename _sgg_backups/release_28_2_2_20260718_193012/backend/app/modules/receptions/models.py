from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database.database import Base


class Reception(Base):
    __tablename__ = "receptions"
    __table_args__ = (
        CheckConstraint("kilometraje IS NULL OR kilometraje >= 0", name="ck_receptions_kilometraje_nonnegative"),
        CheckConstraint("horometro IS NULL OR horometro >= 0", name="ck_receptions_horometro_nonnegative"),
    )

    id = Column(Integer, primary_key=True, index=True)
    numero = Column(String(30), unique=True, nullable=False, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id", ondelete="RESTRICT"), nullable=False, index=True)
    vehiculo_id = Column(Integer, ForeignKey("vehiculos.id", ondelete="RESTRICT"), nullable=False, index=True)
    recepcionista_id = Column(Integer, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False, index=True)
    orden_trabajo_id = Column(
        Integer,
        ForeignKey("ordenes_trabajo.id", ondelete="SET NULL"),
        nullable=True,
        unique=True,
        index=True,
    )

    estado = Column(String(30), nullable=False, default="RECIBIDA", index=True)
    prioridad = Column(String(20), nullable=False, default="NORMAL", index=True)
    motivo_ingreso = Column(Text, nullable=False)
    kilometraje = Column(Integer, nullable=True)
    horometro = Column(Integer, nullable=True)
    nivel_combustible = Column(String(20), nullable=True)
    observaciones = Column(Text, nullable=True)
    danos_visibles = Column(Text, nullable=True)
    fecha_recepcion = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), index=True)
    cancelada_en = Column(DateTime(timezone=True), nullable=True)
    cancelada_por_id = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True)
    motivo_cancelacion = Column(Text, nullable=True)
    active = Column(Boolean, nullable=False, default=True, server_default="true")
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    cliente = relationship("Cliente", lazy="joined")
    vehiculo = relationship("Vehiculo", lazy="joined")
    recepcionista = relationship("Usuario", foreign_keys=[recepcionista_id], lazy="joined")
    cancelada_por = relationship("Usuario", foreign_keys=[cancelada_por_id], lazy="joined")
    orden_trabajo = relationship("OrdenTrabajo", foreign_keys=[orden_trabajo_id], lazy="joined")
    checklist = relationship(
        "ReceptionChecklistItem",
        back_populates="reception",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="ReceptionChecklistItem.id",
    )
    accesorios = relationship(
        "ReceptionAccessory",
        back_populates="reception",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="ReceptionAccessory.id",
    )
    fotos = relationship(
        "ReceptionPhoto",
        back_populates="reception",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="ReceptionPhoto.id",
    )


class ReceptionChecklistItem(Base):
    __tablename__ = "reception_checklist_items"

    id = Column(Integer, primary_key=True)
    reception_id = Column(
        Integer,
        ForeignKey("receptions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    codigo = Column(String(60), nullable=False)
    nombre = Column(String(120), nullable=False)
    estado = Column(String(30), nullable=False, default="BUENO")
    comentario = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    reception = relationship("Reception", back_populates="checklist")


class ReceptionAccessory(Base):
    __tablename__ = "reception_accessories"

    id = Column(Integer, primary_key=True)
    reception_id = Column(
        Integer,
        ForeignKey("receptions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    nombre = Column(String(120), nullable=False)
    entregado = Column(Boolean, nullable=False, default=True, server_default="true")
    observacion = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    reception = relationship("Reception", back_populates="accesorios")


class ReceptionPhoto(Base):
    __tablename__ = "reception_photos"

    id = Column(Integer, primary_key=True)
    reception_id = Column(
        Integer,
        ForeignKey("receptions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    filename = Column(String(255), nullable=False, unique=True)
    original_name = Column(String(255), nullable=True)
    content_type = Column(String(100), nullable=False)
    caption = Column(String(500), nullable=True)
    stage = Column(String(20), nullable=False, default="INICIAL", server_default="INICIAL", index=True)
    created_by_id = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    reception = relationship("Reception", back_populates="fotos")
    created_by = relationship("Usuario", foreign_keys=[created_by_id], lazy="joined")
