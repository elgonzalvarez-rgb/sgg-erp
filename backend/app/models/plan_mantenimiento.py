from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String

from sqlalchemy.orm import relationship

from app.database.database import Base


class PlanMantenimiento(Base):

    __tablename__ = "planes_mantenimiento"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    nombre = Column(
        String(120),
        nullable=False,
    )

    tipo = Column(
        String(30),
        nullable=False,
    )

    intervalo = Column(
        Integer,
        nullable=False,
    )

    programaciones = relationship(
        "ProgramacionMantenimiento",
        back_populates="plan",
        cascade="all, delete-orphan",
    )