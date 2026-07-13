# Sprint 4.1 — Infraestructura de Recepción Inteligente

## Entregado
- Módulo `app/modules/receptions`.
- Recepciones correlativas `REC-000001`.
- OT correlativas `OT-000001`.
- Checklist y accesorios.
- Creación transaccional de recepción + OT.
- Validación cliente/vehículo y kilometraje.
- Listado, detalle, generación de OT y cancelación.
- RBAC con `receptions.view`, `receptions.manage` y `work_orders.create`.

## Endpoints
- `GET /receptions/`
- `GET /receptions/{id}`
- `POST /receptions/`
- `POST /receptions/{id}/generate-work-order`
- `POST /receptions/{id}/cancel`

## Prueba mínima de POST
```json
{
  "cliente_id": 1,
  "vehiculo_id": 1,
  "prioridad": "NORMAL",
  "motivo_ingreso": "Revisión general y ruido en tren delantero",
  "kilometraje": 125000,
  "nivel_combustible": "1/2",
  "observaciones": "Cliente solicita diagnóstico previo a reparación",
  "danos_visibles": "Rayón leve en puerta derecha",
  "checklist": [
    {"codigo": "LUCES", "nombre": "Luces", "estado": "BUENO"},
    {"codigo": "NEUMATICOS", "nombre": "Neumáticos", "estado": "OBSERVACION", "comentario": "Desgaste delantero"}
  ],
  "accesorios": [
    {"nombre": "Llave de ruedas", "entregado": true},
    {"nombre": "Extintor", "entregado": true}
  ],
  "generar_ot": true
}
```

## Criterios de aceptación
- Migración aplicada sin errores.
- Swagger muestra la etiqueta Recepción Inteligente.
- El POST crea recepción y OT en una transacción.
- El número de recepción y OT son correlativos.
- Un usuario sin permiso recibe 403.
- El kilometraje del vehículo se actualiza solo si aumenta.
