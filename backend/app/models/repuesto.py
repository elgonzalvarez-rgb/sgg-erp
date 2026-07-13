from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
)

from app.database.database import Base

class Repuesto(Base):

    __tablename__ = "repuestos"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    codigo = Column(
        String(50),
        unique=True,
        nullable=False,
    )

    nombre = Column(
        String(200),
        nullable=False,
    )

    descripcion = Column(
        String(500),
    )

    unidad = Column(
        String(30),
    )

    stock = Column(
        Float,
        default=0,
    )

    precio = Column(
        Float,
        default=0,
    )