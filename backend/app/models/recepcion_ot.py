from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
)

from sqlalchemy.orm import relationship

from app.database.database import Base

class RecepcionOT(Base):

    __tablename__ = "recepcion_ot"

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
        unique=True,
        nullable=False,
    )

    kilometraje = Column(
        Integer,
        nullable=True,
    )

    combustible = Column(
        String(30),
        nullable=True,
    )

    luces = Column(
        String(30),
        default="Bueno",
    )

    neumaticos = Column(
        String(30),
        default="Bueno",
    )

    frenos = Column(
        String(30),
        default="Bueno",
    )

    bateria = Column(
        String(30),
        default="Bueno",
    )

    espejos = Column(
        String(30),
        default="Bueno",
    )

    limpiaparabrisas = Column(
        String(30),
        default="Bueno",
    )

    bocina = Column(
        String(30),
        default="Bueno",
    )

    gata = Column(
        String(30),
        default="Sí",
    )

    llave_ruedas = Column(
        String(30),
        default="Sí",
    )

    triangulos = Column(
        String(30),
        default="Sí",
    )

    extintor = Column(
        String(30),
        default="Sí",
    )

    documentacion = Column(
        String(30),
        default="Completa",
    )

    observaciones = Column(
        String(1000),
        nullable=True,
    )

    fecha_recepcion = Column(
        DateTime,
        default=datetime.utcnow,
    )

    # ==========================================
    # RELACIÓN
    # ==========================================

    orden = relationship(
        "OrdenTrabajo",
        back_populates="recepcion",
    )