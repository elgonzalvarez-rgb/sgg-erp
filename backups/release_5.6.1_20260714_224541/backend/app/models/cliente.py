from sqlalchemy import (
    Column,
    Integer,
    String,
)

from sqlalchemy.orm import relationship

from app.database.database import Base


class Cliente(Base):

    __tablename__ = "clientes"

    # ==========================================
    # CAMPOS
    # ==========================================

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    rut = Column(
        String(20),
        unique=True,
        nullable=False,
        index=True,
    )

    nombre = Column(
        String(200),
        nullable=False,
        index=True,
    )

    telefono = Column(
        String(30),
        nullable=True,
    )

    email = Column(
        String(150),
        nullable=True,
        index=True,
    )

    direccion = Column(
        String(250),
        nullable=True,
    )

    comuna = Column(
        String(100),
        nullable=True,
    )

    ciudad = Column(
        String(100),
        nullable=True,
    )

    giro = Column(
        String(150),
        nullable=True,
    )

    contacto = Column(
        String(150),
        nullable=True,
    )

    # ==========================================
    # RELACIONES
    # ==========================================

    vehiculos = relationship(
        "Vehiculo",
        back_populates="cliente",
        cascade="all, delete-orphan",
    )

    ordenes_trabajo = relationship(
        "OrdenTrabajo",
        back_populates="cliente",
        cascade="all, delete-orphan",
    )