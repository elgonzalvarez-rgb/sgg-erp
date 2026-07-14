# Sprint 5.2 — Ejecución técnica de OT

## Entrega

- Mano de obra asociada a cada orden.
- Repuestos y materiales asociados a cada orden.
- Cálculo backend de subtotal, descuento, IVA y total.
- Eliminación controlada de líneas.
- Historial auditable de cambios.
- Regla: no pasar a Cotización sin diagnóstico.

## Endpoints

- `POST /work-orders/{id}/labor`
- `DELETE /work-orders/{id}/labor/{item_id}`
- `POST /work-orders/{id}/parts`
- `DELETE /work-orders/{id}/parts/{item_id}`
- `PATCH /work-orders/{id}/discount`

## Base de datos

No requiere migración: reutiliza `mano_obra_ot`, `repuestos_ot`, `historial_ot` y `ordenes_trabajo`.

## Prueba

1. Abrir una OT.
2. Agregar diagnóstico.
3. Agregar mano de obra.
4. Agregar repuesto.
5. Aplicar descuento.
6. Confirmar subtotal, IVA y total.
7. Revisar historial.
