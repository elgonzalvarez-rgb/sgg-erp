# Patch de estabilización Sprint 5.2

## Cambios

- API oficial de recepción: `/receptions/`.
- API oficial de OT: `/work-orders/`.
- Routers heredados fuera del registro de FastAPI.
- `repository.py` usa anotaciones diferidas para evitar el choque con el método `list`.
- `OrdenDetallePage.jsx` utiliza `DeleteIcon`.
- La pantalla distingue:
  - `401`: sesión expirada y redirección al login;
  - `403`: permisos insuficientes;
  - `404`: OT inexistente;
  - otros errores: mensaje real de la API.

## Seguridad

No modifica `.env`, contraseñas, claves JWT ni la base de datos.
