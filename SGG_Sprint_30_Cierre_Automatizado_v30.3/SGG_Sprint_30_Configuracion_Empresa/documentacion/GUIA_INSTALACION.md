# SGG Sprint 30 — Configuración de empresa y sucursales

## Alcance entregado
- Configuración central de empresa.
- Parámetros tributarios y operativos.
- Identidad corporativa y azul SGG `#145DA0`.
- Catálogo de sucursales.
- API REST de configuración.
- Pantalla React de configuración.
- Guardado mediante botón y texto `Control + S`.
- Instalación con respaldo y rollback.

## Instalación
1. Descomprime el paquete.
2. Copia la carpeta completa dentro de la raíz de `C:\Users\elgon\Desktop\SGG`.
3. Ejecuta `instalar_aqui\INSTALAR_SPRINT_30.bat`.
4. Aplica `backend\migrations_sprint_30.sql` en la base de datos SGG mediante pgAdmin.
5. Integra en `AppRouter.jsx`:
   ```jsx
   const ConfiguracionEmpresaPage = lazy(() => import("../pages/ConfiguracionEmpresaPage"));
   <Route path="/configuracion" element={<ConfiguracionEmpresaPage />} />
   ```
6. Agrega al menú lateral una opción `Configuración` apuntando a `/configuracion`.
7. Ejecuta `verificar_aqui\VERIFICAR_SPRINT_30.bat`.
8. Inicia backend y frontend y prueba:
   - `GET /configuracion/empresa`
   - `PUT /configuracion/empresa`
   - `GET /configuracion/sucursales`

## Seguridad
La ruta queda lista para incorporar la dependencia RBAC vigente del proyecto. Como los nombres exactos de permisos pueden variar entre releases, el paquete no inventa una dependencia que pueda bloquear el sistema. Se recomienda protegerla con `settings.view` y `settings.edit`.

## Rollback
Ejecuta `rollback\ROLLBACK_SPRINT_30.bat`. Para revertir la base de datos:
```sql
DROP TABLE IF EXISTS sucursales;
DROP TABLE IF EXISTS configuracion_empresa;
```
