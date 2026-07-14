# Sprint 5.1 — Núcleo operativo de Órdenes de Trabajo

## Alcance

- API modular `/work-orders`.
- Listado con búsqueda y filtros.
- Detalle operativo de OT.
- Asignación y reasignación de mecánicos.
- Flujo controlado de estados.
- Registro de diagnóstico y observaciones.
- Historial auditable de cambios.
- Protección RBAC con permisos existentes `work_orders.view` y `work_orders.update`.
- Integración directa con las OT creadas desde Recepción Inteligente.

## Endpoints

- `GET /work-orders/`
- `GET /work-orders/mechanics`
- `GET /work-orders/{id}`
- `PATCH /work-orders/{id}/mechanic`
- `PATCH /work-orders/{id}/status`
- `PATCH /work-orders/{id}/diagnosis`

## Flujo principal

Recepción → Diagnóstico → Cotización → Esperando aprobación → En reparación → Control de calidad → Terminada → Entregada.

Estados alternativos: Esperando repuestos, Pausada y Cancelada.

## Base de datos

Esta entrega reutiliza `ordenes_trabajo`, `historial_ot`, `usuarios`, `clientes` y `vehiculos`. No requiere una migración adicional.
