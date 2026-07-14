from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database.database import Base


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False, index=True)
    correo = Column(String(120), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)

    # Campo legado conservado durante la transición. La autorización usa role_id.
    rol = Column(String(30), nullable=False, default="Mecánico")
    role_id = Column(Integer, ForeignKey("roles.id", ondelete="RESTRICT"), nullable=False, index=True)

    activo = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )
    ultimo_login = Column(DateTime(timezone=True), nullable=True)

    role = relationship("Role", back_populates="users", lazy="selectin")
    ordenes = relationship(
        "OrdenTrabajo",
        foreign_keys="OrdenTrabajo.mecanico_id",
        back_populates="mecanico",
    )
