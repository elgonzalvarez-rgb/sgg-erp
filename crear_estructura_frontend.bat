```bat
@echo off
echo ============================================
echo   Creando estructura Frontend React SGG
echo ============================================

cd frontend-react

:: Carpetas
mkdir src\api
mkdir src\assets
mkdir src\components\common
mkdir src\components\layout
mkdir src\components\ui
mkdir src\hooks
mkdir src\layouts
mkdir src\pages\Dashboard
mkdir src\pages\Clientes
mkdir src\pages\Vehiculos
mkdir src\pages\OrdenesTrabajo
mkdir src\pages\Inventario
mkdir src\pages\Proveedores
mkdir src\pages\Facturacion
mkdir src\pages\Reportes
mkdir src\pages\Configuracion
mkdir src\pages\Login
mkdir src\pages\NotFound
mkdir src\routes
mkdir src\services
mkdir src\styles
mkdir src\utils
mkdir src\contexts

:: Archivos principales
type nul > src\api\axios.js

type nul > src\services\clienteService.js
type nul > src\services\vehiculoService.js
type nul > src\services\ordenTrabajoService.js
type nul > src\services\inventarioService.js

type nul > src\layouts\DashboardLayout.jsx

type nul > src\components\layout\Navbar.jsx
type nul > src\components\layout\Sidebar.jsx
type nul > src\components\layout\Footer.jsx

type nul > src\routes\AppRoutes.jsx

type nul > src\pages\Dashboard\Dashboard.jsx
type nul > src\pages\Clientes\Clientes.jsx
type nul > src\pages\Vehiculos\Vehiculos.jsx
type nul > src\pages\OrdenesTrabajo\OrdenesTrabajo.jsx
type nul > src\pages\Inventario\Inventario.jsx
type nul > src\pages\Proveedores\Proveedores.jsx
type nul > src\pages\Facturacion\Facturacion.jsx
type nul > src\pages\Reportes\Reportes.jsx
type nul > src\pages\Configuracion\Configuracion.jsx
type nul > src\pages\Login\Login.jsx
type nul > src\pages\NotFound\NotFound.jsx

type nul > src\styles\theme.js

echo.
echo ============================================
echo      Estructura creada correctamente
echo ============================================

pause