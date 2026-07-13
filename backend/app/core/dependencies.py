from sqlalchemy.orm import Session
from fastapi import Depends

from app.database.database import get_db

from app.services.cliente_service import ClienteService
from app.services.vehiculo_service import VehiculoService
from app.services.usuario_service import UsuarioService
from app.services.repuesto_service import RepuestoService
from app.services.orden_trabajo_service import OrdenTrabajoService
from app.services.recepcion_ot_service import RecepcionOTService
from app.services.historial_ot_service import HistorialOTService
from app.services.repuesto_ot_service import RepuestoOTService
from app.services.mano_obra_ot_service import ManoObraOTService
from app.services.servicio_ot_service import ServicioOTService
from app.services.factura_service import FacturaService
from app.services.plan_mantenimiento_service import PlanMantenimientoService
from app.services.programacion_mantenimiento_service import ProgramacionMantenimientoService


# ---------------- CLIENTES ----------------

def get_cliente_service(
    db: Session = Depends(get_db),
):
    return ClienteService(db)


# ---------------- VEHICULOS ----------------

def get_vehiculo_service(
    db: Session = Depends(get_db),
):
    return VehiculoService(db)


# ---------------- USUARIOS ----------------

def get_usuario_service(
    db: Session = Depends(get_db),
):
    return UsuarioService(db)


# ---------------- REPUESTOS ----------------

def get_repuesto_service(
    db: Session = Depends(get_db),
):
    return RepuestoService(db)


# ---------------- OT ----------------

def get_orden_trabajo_service(
    db: Session = Depends(get_db),
):
    return OrdenTrabajoService(db)


def get_recepcion_ot_service(
    db: Session = Depends(get_db),
):
    return RecepcionOTService(db)


def get_historial_ot_service(
    db: Session = Depends(get_db),
):
    return HistorialOTService(db)


def get_repuesto_ot_service(
    db: Session = Depends(get_db),
):
    return RepuestoOTService(db)


def get_mano_obra_ot_service(
    db: Session = Depends(get_db),
):
    return ManoObraOTService(db)


def get_servicio_ot_service(
    db: Session = Depends(get_db),
):
    return ServicioOTService(db)


# ---------------- FACTURAS ----------------

def get_factura_service(
    db: Session = Depends(get_db),
):
    return FacturaService(db)


# ---------------- MANTENIMIENTO ----------------

def get_plan_mantenimiento_service(
    db: Session = Depends(get_db),
):
    return PlanMantenimientoService(db)


def get_programacion_mantenimiento_service(
    db: Session = Depends(get_db),
):
    return ProgramacionMantenimientoService(db)
# ---------------- DASHBOARD ----------------

from app.services.dashboard_service import DashboardService


def get_dashboard_service(
    db: Session = Depends(get_db),
):
    return DashboardService(db)