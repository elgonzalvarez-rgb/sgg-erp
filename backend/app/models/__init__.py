from app.modules.security.models import Permission, Role, role_permissions
from app.modules.receptions.models import Reception, ReceptionAccessory, ReceptionChecklistItem
from app.modules.scheduling.models import ScheduleEvent, ScheduleEventHistory, WorkshopResource

from .cliente import Cliente
from .cotizacion import Cotizacion, CotizacionItem
from .ejecucion_ot import EjecucionOT
from .movimiento_inventario import MovimientoInventario
from .factura import Factura
from .historial_ot import HistorialOT
from .mano_obra_ot import ManoObraOT
from .orden_trabajo import OrdenTrabajo
from .plan_mantenimiento import PlanMantenimiento
from .programacion_mantenimiento import ProgramacionMantenimiento
from .recepcion_ot import RecepcionOT
from .repuesto import Repuesto
from .repuesto_ot import RepuestoOT
from .servicio_ot import ServicioOT
from .usuario import Usuario
from .vehiculo import Vehiculo

__all__ = [
    "Permission", "Role", "role_permissions", "Cliente", "Cotizacion", "CotizacionItem", "EjecucionOT", "MovimientoInventario", "Vehiculo", "Usuario",
    "OrdenTrabajo", "HistorialOT", "RecepcionOT", "Repuesto", "RepuestoOT",
    "ManoObraOT", "ServicioOT", "Factura", "PlanMantenimiento",
    "ProgramacionMantenimiento", "Reception", "ReceptionChecklistItem",
    "ReceptionAccessory", "ScheduleEvent", "ScheduleEventHistory", "WorkshopResource",
]
from app.models.configuracion_empresa import ConfiguracionEmpresa, Sucursal
