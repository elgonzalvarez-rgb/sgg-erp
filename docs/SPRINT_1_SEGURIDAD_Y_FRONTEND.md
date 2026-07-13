# Sprint 1 — Seguridad base y frontend consolidado

## Objetivo

Dejar SGG ejecutable en Windows sin Docker, con una sola aplicación React, rutas protegidas y autenticación JWT coherente entre backend y frontend.

## Entregables

- Login por correo y contraseña.
- Endpoint `POST /auth/login`.
- Endpoint protegido `GET /auth/me`.
- Token JWT usando `SECRET_KEY` del archivo `.env`.
- Sesión persistente en el navegador.
- Interceptor Axios para adjuntar el token.
- Cierre automático de sesión ante HTTP 401.
- Un solo router React.
- Un solo layout principal.
- Rutas con carga diferida.
- Página 404.
- Script para crear o actualizar el administrador.
- Scripts de instalación e inicio local para Windows.

## Instalación

1. Copia `backend/.env.example` como `backend/.env`.
2. En `backend/.env`, coloca la contraseña real de PostgreSQL y una `SECRET_KEY` segura.
3. Confirma que la base indicada en `DB_NAME` existe en pgAdmin.
4. Ejecuta `scripts/instalar_local.bat`.
5. Ejecuta `scripts/inicializar_bd.bat`.
6. Ejecuta `scripts/crear_admin.bat`.
7. Abre `scripts/iniciar_backend.bat`.
8. Abre `scripts/iniciar_frontend.bat`.

## URLs

- Frontend: `http://localhost:5173`
- API: `http://127.0.0.1:8000`
- Swagger: `http://127.0.0.1:8000/docs`
- Salud: `http://127.0.0.1:8000/health`

## Criterios de aceptación

- `/health` informa `database: connected`.
- El administrador puede iniciar sesión.
- Al recargar el navegador, la sesión se conserva.
- Sin token no se puede acceder al dashboard.
- El botón “Salir” elimina la sesión.
- `npm run build` termina correctamente.
