# Sprint 5.3.1 — Mecánico, diagnóstico e historial

## Alcance cerrado

Este sprint modifica únicamente:

### Backend

- `backend/app/modules/work_orders/api.py`
- `backend/app/modules/work_orders/repository.py`
- `backend/app/modules/work_orders/schemas.py`
- `backend/app/modules/work_orders/service.py`
- `backend/tests/test_work_orders_5_3_1.py`

### Frontend

- `frontend-react/src/api/workOrdersApi.js`
- `frontend-react/src/pages/ordenes/OrdenDetallePage.jsx`

### Soporte

- `scripts/verificar_sprint_5_3_1.py`
- `scripts/APLICAR_SPRINT_5_3_1.bat`
- `docs/SPRINT_5_3_1_DIAGNOSTICO.md`

## No se modifica

- `.git`
- `backend/.env`
- `backend/venv`
- `frontend-react/node_modules`
- migraciones Alembic
- tablas PostgreSQL
- recepción
- clientes
- vehículos
- inventario
- totales y descuentos
- reglas de estados existentes

## Mejoras incorporadas

### Mecánicos

- El backend acepta únicamente usuarios activos.
- El rol debe estar activo y tener código `MECHANIC`.
- Se impide guardar la misma asignación sin cambios.
- El historial diferencia asignación, reasignación y eliminación.
- El comentario registra los nombres anterior y nuevo.

### Diagnóstico

- Normalización de espacios.
- Rechazo de diagnósticos vacíos o demasiado cortos.
- Se impide guardar cuando no existen cambios.
- Se informa si cambió diagnóstico, observaciones o ambos.
- React deshabilita Guardar hasta detectar cambios reales.

### Historial

- Actualización inmediata sin recargar el navegador.
- Fecha, usuario, acción y comentario.
- Etiquetas de acción legibles.

## Instalación

Detén backend y frontend.

Desde la carpeta descomprimida:

```cmd
scripts\APLICAR_SPRINT_5_3_1.bat C:\Users\elgon\Desktop\SGG
```

También se puede copiar manualmente el contenido del paquete sobre la raíz de SGG.

## Inicio

Backend:

```cmd
cd /d C:\Users\elgon\Desktop\SGG\backend
venv\Scripts\activate.bat
python -m uvicorn main:app --reload
```

Frontend:

```cmd
cd /d C:\Users\elgon\Desktop\SGG\frontend-react
npm run dev
```

## Prueba funcional

1. Abrir `/ot/5`.
2. Asignar un mecánico.
3. Confirmar el nombre en Información operativa.
4. Confirmar evento en Historial.
5. Escribir diagnóstico y observaciones.
6. Guardar.
7. Confirmar evento `Diagnóstico actualizado`.
8. Intentar guardar nuevamente sin cambios: el botón debe permanecer deshabilitado.
9. Reasignar a otro mecánico.
10. Confirmar que el historial mencione ambos nombres.

## Git

```cmd
git add .
git commit -m "Sprint 5.3.1: mecanico diagnostico e historial"
git tag sprint-5.3.1
git status
```
