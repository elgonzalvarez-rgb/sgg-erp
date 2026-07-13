# Auditoría inicial SGG ERP

## Correcciones aplicadas

1. Se reparó `backend/app/workflows/orden_trabajo_workflow.py`.
   - Eliminada la clase duplicada.
   - Corregido el `import` pegado en la línea del método `cerrar`.
   - Backend validado con `python -m compileall`.

2. Se corrigió la incompatibilidad de compilación del frontend.
   - Vite fijado en `7.2.4`.
   - `@vitejs/plugin-react` fijado en `5.1.1`.
   - Frontend validado con `npm run build`.

3. Se creó `backend/.env.example` sin credenciales reales.

4. El paquete limpio excluye:
   - `.env`
   - `venv`
   - `node_modules`
   - `__pycache__`
   - archivos ZIP duplicados
   - compilaciones temporales

## Hallazgos pendientes

- Hay dos routers React y páginas/componentes duplicados. Debe consolidarse una sola arquitectura.
- `Base.metadata.create_all()` se ejecuta al importar `main.py`; conviene usar Alembic como única fuente de migraciones.
- `/health` declara la base de datos conectada sin ejecutar una consulta real.
- El bundle principal supera 1,4 MB; conviene agregar carga diferida por rutas.
- Falta una suite de pruebas automatizadas para autenticación, clientes, vehículos y órdenes de trabajo.
- Conviene separar configuraciones de desarrollo, pruebas y producción.

## Validaciones realizadas

- Backend: compilación Python correcta.
- Frontend: build de producción correcto.
