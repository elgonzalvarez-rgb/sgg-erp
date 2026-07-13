from datetime import datetime

from sqlalchemy import Column
from sqlalchemy import DateTime
from sqlalchemy import Float
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import String

from app.database.database import Base


class Factura(Base):
    __tablename__ = "facturas"

    id = Column(Integer, primary_key=True, index=True)

    numero = Column(String(30), unique=True, nullable=False)

    orden_trabajo_id = Column(
        Integer,
        ForeignKey("ordenes_trabajo.id"),
        nullable=False,
    )

    cliente_id = Column(
        Integer,
        ForeignKey("clientes.id"),
        nullable=False,
    )

    fecha_emision = Column(
        DateTime,
        default=datetime.utcnow,
    )

    subtotal = Column(Float, default=0)

    descuento = Column(Float, default=0)

    neto = Column(Float, default=0)

    iva = Column(Float, default=0)

    total = Column(Float, default=0)

    estado = Column(
        String(20),
        default="BORRADOR",
    )

    observacion = Column(String(300))

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
    )

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )