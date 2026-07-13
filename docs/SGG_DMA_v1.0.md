# SGG ERP — Documento Maestro de Arquitectura v1.0

**Estado:** Aprobado para Sprint 2  
**Fecha:** 12 de julio de 2026  
**Objetivo rector:** construir un ERP modular, seguro y auditable, preparado para venderse como SaaS o instalación privada.

## 1. Visión
SGG ERP será una plataforma para talleres mecánicos, empresas de transporte y organizaciones con flotas. Debe operar desde un taller pequeño hasta una empresa con múltiples sucursales.

## 2. Principios
- Modularidad por dominio.
- Seguridad por defecto.
- Alembic como única vía de cambios de esquema.
- Observabilidad y auditoría.
- Frontend consistente y reutilizable.
- Un solo producto con capacidades por plan comercial.

## 3. Módulos
- Núcleo: autenticación, usuarios, roles, permisos y auditoría.
- Clientes: clientes, contactos, sucursales, contratos y documentos.
- Flotas: vehículos, conductores, lecturas y documentación.
- Taller: recepción, diagnóstico, cotización, ejecución, control de calidad y cierre.
- Inventario: repuestos, bodegas, movimientos, kardex, proveedores y compras.
- Mantenimiento: planes, programación, alertas y calendario.
- Comercial: cotizaciones, facturas operativas y pagos.
- Reportes: dashboard, KPIs y exportaciones.
- Portal cliente: seguimiento, aprobaciones, documentos e historial.

## 4. Arquitectura
```text
backend/
  app/
    core/
    database/
    auth/
    modules/
      usuarios/
      clientes/
      vehiculos/
      ordenes/
      inventario/
      mantenimiento/
      reportes/
    integrations/
    notifications/
    middleware/
    utils/
  migrations/
  scripts/
  tests/
  main.py
```

Capas: API → Servicio → Repositorio → Modelo. Los esquemas Pydantic definen contratos y los eventos desacoplan notificaciones.

## 5. Flujo de orden de trabajo
Recepción → Diagnóstico → Cotización → Aprobación → Asignación → Ejecución → Control de calidad → Entrega → Cierre.

Estados propuestos:
`BORRADOR`, `RECIBIDA`, `EN_DIAGNOSTICO`, `COTIZADA`, `PENDIENTE_APROBACION`, `APROBADA`, `EN_EJECUCION`, `EN_CONTROL_CALIDAD`, `LISTA_PARA_ENTREGA`, `CERRADA`, `CANCELADA`.

## 6. Seguridad
RBAC con permisos `recurso.accion`. Roles base:
- Administrador
- Supervisor
- Mecánico
- Bodega
- Cliente

Controles: contraseñas seguras, refresh tokens revocables, bloqueo por intentos, auditoría, permisos backend/frontend y secretos fuera de Git.

## 7. Comercialización
- Starter: hasta 5 usuarios.
- Professional: hasta 30 usuarios, inventario, mantenimiento y KPIs.
- Enterprise: multiempresa, API, integraciones, portal cliente e IA.

## 8. Definición de terminado
- Backend compila, migra y valida permisos.
- Frontend compila y maneja carga/error.
- Migraciones documentadas.
- Sin secretos en Git.
- README y CHANGELOG actualizados.
- Commit limpio en rama del sprint.

## 9. Roadmap
| Sprint | Objetivo | Estado |
|---|---|---|
| 0 | Entorno y fundación | Completado |
| 1 | Login y base técnica | Completado |
| 2 | Arquitectura, errores y seguridad base | En curso |
| 3 | Usuarios, roles y permisos | Pendiente |
| 4 | Clientes y contactos | Pendiente |
| 5 | Vehículos y flotas | Pendiente |
| 6 | Órdenes de trabajo | Pendiente |
| 7 | Inventario y compras | Pendiente |
| 8 | Mantenimiento preventivo | Pendiente |
| 9 | Dashboard y reportes | Pendiente |
| 10 | Portal cliente e integraciones | Pendiente |

## 10. Próxima ejecución
**Sprint 2.2 — Seguridad comercial:** catálogo de permisos, asignación rol-permiso, dependencias reutilizables, protección de endpoints y respuestas 401/403 uniformes.
