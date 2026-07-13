from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    Integer,
    String,
    Text,
)

from app.database.database import Base


class Auditoria(Base):

    __tablename__ = "auditoria"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    tabla = Column(
        String(100),
        nullable=False,
    )

    registro_id = Column(
        Integer,
        nullable=False,
    )

    accion = Column(
        String(30),
        nullable=False,
    )

    usuario = Column(
        String(150),
        nullable=False,
        default="Sistema",
    )

    descripcion = Column(
        Text,
        nullable=True,
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
    )