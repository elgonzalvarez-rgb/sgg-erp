# Entrega 0 — Fundación profesional

## Alcance realizado

- Configuración central tipada por ambiente.
- Una sola conexión SQLAlchemy y compatibilidad temporal del módulo antiguo.
- Eliminación de `create_all()` durante el arranque de la API.
- Alembic corregido para utilizar el `Base` real del proyecto.
- Health check real contra PostgreSQL.
- Docker Compose para PostgreSQL, FastAPI y React.
- Dockerfiles de backend y frontend.
- Nginx preparado para SPA y proxy `/api`.
- Ruff, Pytest y prueba inicial de configuración.
- Pipeline de calidad en GitHub Actions.
- Plantilla segura de variables de entorno.

## Criterios de aceptación

1. `python -m compileall app main.py` termina sin errores.
2. `npm run build` genera `dist/` sin errores.
3. `docker compose config` valida el archivo Compose.
4. `/health` responde 200 solo si PostgreSQL está disponible.
5. La API no crea ni modifica tablas automáticamente al arrancar.

## Arranque recomendado en Windows

```powershell
cd C:\Users\TU_USUARIO\Desktop\SGG
copy backend\.env.example backend\.env
docker compose up --build
```

Servicios:

- Frontend: http://localhost:5173
- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- PostgreSQL: localhost:5432

## Migraciones

Para una instalación nueva que todavía no tenga migración inicial:

```powershell
cd backend
python scripts\init_db.py
```

Este comando es únicamente un puente para la base heredada. Desde la próxima entrega, todos los cambios de esquema deben generarse con Alembic:

```powershell
alembic revision --autogenerate -m "descripcion"
alembic upgrade head
```
