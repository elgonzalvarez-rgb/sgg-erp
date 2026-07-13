from sqlalchemy import Boolean
from sqlalchemy import Column
from sqlalchemy import Date
from sqlalchemy import ForeignKey
from sqlalchemy import Integer

from sqlalchemy.orm import relationship

from app.database.database import Base


class ProgramacionMantenimiento(Base):

    __tablename__ = "programacion_mantenimiento"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    plan_id = Column(
        Integer,
        ForeignKey("planes_mantenimiento.id"),
        nullable=False,
    )

    vehiculo_id = Column(
        Integer,
        ForeignKey("vehiculos.id"),
        nullable=False,
    )

    proximo_km = Column(Integer)

    proxima_fecha = Column(Date)

    proximas_horas = Column(Integer)

    alerta_generada = Column(
        Boolean,
        default=False,
    )

    ot_generada = Column(
        Boolean,
        default=False,
    )

    plan = relationship(
        "PlanMantenimiento",
        back_populates="programaciones",
    )

    vehiculo = relationship(
        "Vehiculo",
    )