import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.communications.subscribers import EmailSubscriber
from app.config.settings import settings
from app.core.error_handlers import register_exception_handlers
from app.core.correlation import CorrelationIdMiddleware
from app.core.security_operations import SecurityOperationsMiddleware
from app.core.events.dispatcher import EventDispatcher
from app.database.database import engine
from app.modules.quotes.api import router as quotes_router
from app.modules.activity.api import router as activity_router
from app.modules.auto_procurement.api import router as auto_procurement_router
from app.modules.inventory_integration.api import router as inventory_integration_router
from app.modules.integrated_operations.api import router as integrated_operations_router
from app.modules.enterprise_audit.api import router as enterprise_audit_router
from app.modules.finance.api import router as purchasing_router
from app.modules.master_data.api import router as master_data_router
from app.modules.operational_workflows.api import router as operational_workflows_router
from app.modules.receptions.api import router as receptions_router
from app.modules.security.api import router as security_router
from app.modules.scheduling.api import router as scheduling_router
from app.modules.users.api import router as usuario_router
from app.modules.work_orders.api import router as work_orders_router
from app.modules.workshop_control.api import router as workshop_control_router
from app.routes.auth import router as auth_router
from app.routes.cliente import router as cliente_router
from app.routes.dashboard import router as dashboard_router
from app.routes.factura import router as factura_router
from app.routes.plan_mantenimiento import router as plan_mantenimiento_router
from app.routes.programacion_mantenimiento import router as programacion_mantenimiento_router
from app.routes.repuesto import router as repuesto_router
from app.routes.vehiculos import router as vehiculo_router
from app.routes import configuracion_empresa

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("sgg")


@asynccontextmanager
async def lifespan(app: FastAPI):
    dispatcher = EventDispatcher()
    dispatcher.register(EmailSubscriber())
    app.state.dispatcher = dispatcher

    logger.info(
        "%s %s iniciado (%s)",
        settings.APP_NAME,
        settings.APP_VERSION,
        settings.ENVIRONMENT,
    )
    yield
    engine.dispose()
    logger.info("%s detenido", settings.APP_NAME)


from app.modules.commercial_experience.api import router as commercial_experience_router
from app.modules.release_candidate.api import router as release_candidate_router
from app.modules.system_health.api import router as system_health_router
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Sistema de Gestión General de Mantenimiento",
    lifespan=lifespan,
    docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
    redoc_url="/redoc" if settings.ENVIRONMENT != "production" else None,
)

development_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

configured_origins = list(
    getattr(settings, "cors_origins", []) or []
)

allowed_origins = list(
    dict.fromkeys(
        configured_origins
        + (development_origins if settings.ENVIRONMENT != "production" else [])
    )
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
register_exception_handlers(app)
app.add_middleware(CorrelationIdMiddleware)
app.add_middleware(SecurityOperationsMiddleware)

# API oficial. Los routers heredados de OT y recepción permanecen en disco,
# pero no se registran para evitar rutas duplicadas en Swagger.
routers = (
    auth_router,
    security_router,
    usuario_router,
    cliente_router,
    vehiculo_router,
    repuesto_router,
    receptions_router,
    scheduling_router,
    operational_workflows_router,
    work_orders_router,
    quotes_router,
    purchasing_router,
    master_data_router,
    plan_mantenimiento_router,
    programacion_mantenimiento_router,
    factura_router,
    dashboard_router,
    activity_router,
    inventory_integration_router,
    integrated_operations_router,
    auto_procurement_router,
    enterprise_audit_router,
    workshop_control_router,
)

for router in routers:
    app.include_router(router)
app.include_router(commercial_experience_router)


@app.get("/", tags=["Sistema"])
def root():
    return {
        "success": True,
        "data": {
            "sistema": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "entorno": settings.ENVIRONMENT,
            "estado": "online",
        },
    }


@app.get("/health", tags=["Sistema"])
def health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        logger.exception("Falló la comprobación de PostgreSQL")
        return {
            "success": False,
            "status": "unhealthy",
            "database": "disconnected",
            "api": "online",
        }

    return {
        "success": True,
        "status": "healthy",
        "database": "connected",
        "api": "online",
    }


app.include_router(release_candidate_router)

app.include_router(system_health_router)
app.include_router(configuracion_empresa.router)
