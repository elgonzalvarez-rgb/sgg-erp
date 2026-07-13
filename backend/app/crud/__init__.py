from .cliente import ClienteCRUD
from .vehiculo import VehiculoCRUD
from .usuario import UsuarioCRUD

from .orden_trabajo import OrdenTrabajoCRUD
from .recepcion_ot import RecepcionOTCRUD
from .historial_ot import HistorialOTCRUD

from .repuesto import RepuestoCRUD
from .repuesto_ot import RepuestoOTCRUD

from .mano_obra_ot import ManoObraOTCRUD
from .servicio_ot import ServicioOTCRUD

from .factura import FacturaCRUD

__all__ = [
    "ClienteCRUD",
    "VehiculoCRUD",
    "UsuarioCRUD",
    "OrdenTrabajoCRUD",
    "RecepcionOTCRUD",
    "HistorialOTCRUD",
    "RepuestoCRUD",
    "RepuestoOTCRUD",
    "ManoObraOTCRUD",
    "ServicioOTCRUD",
    "FacturaCRUD",
]