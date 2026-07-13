from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
)

from sqlalchemy.orm import relationship

from sqlalchemy.sql import func

from app.database.database import Base


class Notification(Base):

    __tablename__ = "notifications"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    usuario_id = Column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=False,
    )

    titulo = Column(
        String(200),
        nullable=False,
    )

    mensaje = Column(
        String(1000),
        nullable=False,
    )

    tipo = Column(
        String(50),
        default="INFO",
    )

    leida = Column(
        Boolean,
        default=False,
    )

    fecha = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    usuario = relationship(
        "Usuario",
        backref="notificaciones",
    )