from sqlalchemy import (
    Column,
    ForeignKey,
    Integer,
    String,
)

from sqlalchemy.orm import relationship

from app.database.database import Base


class Vehiculo(Base):

    __tablename__ = "vehiculos"

    # ==========================================
    # CAMPOS
    # ==========================================

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    cliente_id = Column(
        Integer,
        ForeignKey("clientes.id"),
        nullable=False,
        index=True,
    )

    patente = Column(
        String(15),
        unique=True,
        nullable=False,
        index=True,
    )

    marca = Column(
        String(100),
        nullable=False,
    )

    modelo = Column(
        String(100),
        nullable=False,
    )

    anio = Column(
        Integer,
        nullable=True,
    )

    color = Column(
        String(50),
        nullable=True,
    )

    vin = Column(
        String(50),
        nullable=True,
        index=True,
    )

    motor = Column(
        String(100),
        nullable=True,
    )

    kilometraje = Column(
        Integer,
        default=0,
        nullable=False,
    )

    # ==========================================
    # RELACIONES
    # ==========================================

    cliente = relationship(
        "Cliente",
        back_populates="vehiculos",
    )

    ordenes_trabajo = relationship(
        "OrdenTrabajo",
        back_populates="vehiculo",
        cascade="all, delete-orphan",
    )