# Sprint 2.2 — Seguridad modular y RBAC

## Objetivo
Evolucionar SGG hacia una arquitectura por módulos e implementar control de acceso basado en roles y permisos.

## Entregables
- Módulos `app/modules/security` y `app/modules/usuarios`.
- Roles base: Administrador, Supervisor, Mecánico, Bodega y Cliente.
- Catálogo inicial de 25 permisos.
- Relación usuario → rol → permisos.
- `/auth/me` devuelve rol y permisos efectivos.
- Endpoints de usuarios protegidos por permisos.
- Routers de negocio con autorización mínima por módulo.
- Menú React filtrado por permisos.
- Migración Alembic `20260712_01_rbac_core.py`.

## Instalación
1. Detener backend con `Ctrl+C`.
2. Activar entorno virtual en `backend`.
3. Ejecutar `alembic upgrade head`.
4. Iniciar backend nuevamente.
5. Cerrar sesión e ingresar otra vez para renovar el token y la sesión.

## Pruebas de aceptación
- `GET /auth/me` devuelve `role_code`, `role_name` y `permissions`.
- Administrador ve todos los módulos.
- Una solicitud sin token a `/clientes/` devuelve 401.
- Un usuario sin permiso devuelve 403.
- `GET /security/roles` lista cinco roles base.
- El frontend compila y oculta menús no autorizados.

## Nota de transición
El campo legado `usuarios.rol` se conserva temporalmente para compatibilidad. El nuevo campo oficial es `usuarios.role_id`.
