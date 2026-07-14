import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.communications.subscribers import EmailSubscriber
from app.config.settings import settings
from app.core.error_handlers import register_exception_handlers
from app.core.events.dispatcher import EventDispatcher
from app.database.database import engine
from app.routes.auth import router as auth_router
from app.routes.cliente import router as cliente_router
from app.routes.dashboard import router as dashboard_router
from app.routes.factura import router as factura_router
from app.routes.historial_ot import router as historial_ot_router
from app.routes.mano_obra_ot import router as mano_obra_ot_router
from app.routes.orden_trabajo import router as orden_trabajo_router
from app.routes.plan_mantenimiento import router as plan_mantenimiento_router
from app.routes.programacion_mantenimiento import (
    router as programacion_mantenimiento_router,
)
from app.routes.recepcion_ot import router as recepcion_ot_router
from app.routes.repuesto import router as repuesto_router
from app.routes.repuesto_ot import router as repuesto_ot_router
from app.routes.servicio_ot import router as servicio_ot_router
from app.modules.security.api import router as security_router
from app.modules.receptions.api import router as receptions_router
from app.modules.users.api import router as usuario_router
from app.modules.work_orders.api import router as work_orders_router
from app.routes.vehiculos import router as vehiculo_router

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


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="ERP de Gestión Integral para Talleres Mecánicos y Flotas",
    lifespan=lifespan,
    docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
    redoc_url="/redoc" if settings.ENVIRONMENT != "production" else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

routers = (
    auth_router,
    security_router,
    receptions_router,
    work_orders_router,
    usuario_router,
    cliente_router,
    vehiculo_router,
    repuesto_router,
    plan_mantenimiento_router,
    programacion_mantenimiento_router,
    orden_trabajo_router,
    recepcion_ot_router,
    historial_ot_router,
    repuesto_ot_router,
    mano_obra_ot_router,
    servicio_ot_router,
    factura_router,
    dashboard_router,
)

for router in routers:
    app.include_router(router)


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