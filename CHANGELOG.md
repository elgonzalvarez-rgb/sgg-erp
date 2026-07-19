# SGG ERP 5.7.1.1

## Correcciones
- Registro idempotente de `purchasing_router` en `main.py`.
- Copia basada únicamente en `VERSION.json`.
- Protección contra payloads residuales o contaminados.
- Compatibilidad con base ya migrada a `20260715_0013`.
- Mantiene respaldo, rollback, validación OpenAPI y build React.

## Sin cambios funcionales
La funcionalidad de órdenes de compra es la misma de la 5.7.1.
