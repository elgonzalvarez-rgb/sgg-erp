# SGG ERP 5.4.3 — Cotización profesional

## Incorporado
- Endpoint `GET /quotes/{quote_id}/pdf`.
- Endpoint `POST /quotes/{quote_id}/duplicate`.
- Endpoint `GET /quotes/{quote_id}/history`.
- Generador PDF ReportLab con QR.
- Historial comercial visible en React.
- Descarga de PDF autenticada.
- Duplicación/versionado controlado.

## Exclusiones deliberadas
- No se implementa envío SMTP en esta release.
- No se cambia el esquema de la base de datos.
- No se modifica el módulo de órdenes de trabajo.


## 5.4.3.1
- Corregido el instalador y el verificador para aplicaciones FastAPI que
  contienen `_IncludedRouter`.
- La comprobación de rutas ahora es recursiva y segura.
- Sin cambios en backend funcional, frontend funcional ni base de datos.


## 5.4.3.2
- Corregido `SyntaxError` del verificador de rutas en Windows.
- La auditoría de rutas FastAPI ahora vive en `verify_routes.py`.
- Sin cambios en los siete archivos funcionales del módulo.


## 5.4.3.3
- Verificación de endpoints basada en el esquema OpenAPI oficial.
- Compatibilidad con la nueva implementación `_IncludedRouter` de FastAPI.
- Diagnóstico adicional de rutas declaradas en `quotes_router`.
