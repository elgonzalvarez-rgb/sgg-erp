# Changelog

## 2.1.0 — Sprint 1

- Seguridad JWT centralizada mediante variables de entorno.
- Endpoints `/auth/login` y `/auth/me` consolidados.
- Contexto de autenticación React unificado.
- Rutas privadas y carga diferida.
- Layout principal con información de sesión y cierre de sesión.
- Página 404.
- Scripts de instalación, creación de administrador e inicio local en Windows.

## [2.2.0] - 2026-07-12
### Added
- Arquitectura modular inicial para seguridad y usuarios.
- RBAC con roles, permisos y asignación de permisos por rol.
- Migración Alembic para seguridad comercial.
- Menú React condicionado por permisos.

### Changed
- `/auth/me` ahora devuelve rol y permisos efectivos.
- Rutas principales requieren autenticación y permiso de módulo.

## Sprint 4.1 — Recepción Inteligente (infraestructura)
- Nuevo módulo modular de recepciones.
- Correlativos REC y OT mediante secuencias PostgreSQL.
- Checklist, accesorios y creación transaccional de OT.
- Endpoints protegidos por RBAC.

## Sprint 5.1 — Órdenes de Trabajo operativas

- Nuevo módulo backend `app.modules.work_orders`.
- Panel React de órdenes con filtros y navegación al detalle.
- Asignación de mecánicos, diagnóstico y flujo controlado de estados.
- Historial auditable de eventos de OT.
- Corrección de relaciones SQLAlchemy entre Usuario y OrdenTrabajo.
