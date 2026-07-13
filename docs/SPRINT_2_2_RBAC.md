# Sprint 2.2 — Arquitectura modular y seguridad RBAC

## Entregables
- Módulos `security` y `users` bajo `app/modules`.
- Roles base: Administrador, Supervisor, Mecánico, Bodega y Cliente.
- 25 permisos por recurso y acción.
- Migración Alembic `20260713_0001`.
- `/auth/me` entrega rol y permisos.
- Endpoints `/security/roles`, `/security/permissions` y `/usuarios` protegidos.
- Menú React filtrado por permisos.

## Instalación
1. Detener Uvicorn.
2. Activar `backend\venv`.
3. Ejecutar `alembic upgrade head`.
4. Reiniciar backend.
5. Salir y volver a ingresar en React.

## Aceptación
- Administrador ve roles, permisos y usuarios.
- Peticiones sin token reciben 401 uniforme.
- Usuario sin permiso recibe 403 uniforme.
- `/auth/me` contiene `role` y `permissions`.
