from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database.database import Base


class EjecucionOT(Base):
    __tablename__ = "ejecuciones_ot"

    id = Column(Integer, primary_key=True, index=True)
    orden_id = Column(
        Integer,
        ForeignKey("ordenes_trabajo.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    mecanico_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False, index=True)
    iniciado_por_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    estado = Column(String(20), nullable=False, default="EN_CURSO", index=True)
    iniciado_en = Column(DateTime, nullable=False, default=datetime.utcnow)
    pausado_en = Column(DateTime, nullable=True)
    finalizado_en = Column(DateTime, nullable=True)
    segundos_acumulados = Column(Integer, nullable=False, default=0)
    comentario = Column(String(1000), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    orden = relationship("OrdenTrabajo")
    mecanico = relationship("Usuario", foreign_keys=[mecanico_id])
    iniciado_por = relationship("Usuario", foreign_keys=[iniciado_por_id])
