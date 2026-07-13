from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
)

from sqlalchemy.orm import relationship

from app.database.database import Base


class HistorialOT(Base):

    __tablename__ = "historial_ot"

    # =====================================================
    # IDENTIFICACIÓN
    # =====================================================

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    orden_id = Column(
        Integer,
        ForeignKey(
            "ordenes_trabajo.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    usuario_id = Column(
        Integer,
        ForeignKey(
            "usuarios.id",
        ),
        nullable=True,
        index=True,
    )

    # =====================================================
    # EVENTO
    # =====================================================

    accion = Column(
        String(100),
        nullable=False,
    )

    estado_anterior = Column(
        String(50),
        nullable=True,
    )

    estado_nuevo = Column(
        String(50),
        nullable=True,
    )

    comentario = Column(
        String(1000),
        nullable=True,
    )

    fecha = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    # =====================================================
    # RELACIONES
    # =====================================================

    orden = relationship(
        "OrdenTrabajo",
        back_populates="historial",
    )

    usuario = relationship(
        "Usuario",
    )