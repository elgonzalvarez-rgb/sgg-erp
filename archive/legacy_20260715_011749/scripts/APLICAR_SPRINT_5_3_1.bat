@echo off
setlocal EnableExtensions
chcp 65001 >nul

set "PROJECT_ROOT=%~1"
if "%PROJECT_ROOT%"=="" set "PROJECT_ROOT=C:\Users\elgon\Desktop\SGG"
set "PACKAGE_ROOT=%~dp0.."

echo ====================================================================
echo SGG ERP - APLICAR SPRINT 5.3.1
echo ====================================================================
echo Proyecto: %PROJECT_ROOT%
echo Paquete:  %PACKAGE_ROOT%
echo.

if not exist "%PROJECT_ROOT%\backend\venv\Scripts\python.exe" (
    echo [ERROR] No existe el entorno virtual del backend.
    exit /b 1
)

if not exist "%PROJECT_ROOT%\backend\.env" (
    echo [ERROR] No existe backend\.env.
    exit /b 1
)

echo [1/5] Copiando archivos del backend...
copy /Y "%PACKAGE_ROOT%\backend\app\modules\work_orders\api.py" "%PROJECT_ROOT%\backend\app\modules\work_orders\api.py" >nul
copy /Y "%PACKAGE_ROOT%\backend\app\modules\work_orders\repository.py" "%PROJECT_ROOT%\backend\app\modules\work_orders\repository.py" >nul
copy /Y "%PACKAGE_ROOT%\backend\app\modules\work_orders\schemas.py" "%PROJECT_ROOT%\backend\app\modules\work_orders\schemas.py" >nul
copy /Y "%PACKAGE_ROOT%\backend\app\modules\work_orders\service.py" "%PROJECT_ROOT%\backend\app\modules\work_orders\service.py" >nul
copy /Y "%PACKAGE_ROOT%\backend\tests\test_work_orders_5_3_1.py" "%PROJECT_ROOT%\backend\tests\test_work_orders_5_3_1.py" >nul

echo [2/5] Copiando archivos del frontend...
copy /Y "%PACKAGE_ROOT%\frontend-react\src\api\workOrdersApi.js" "%PROJECT_ROOT%\frontend-react\src\api\workOrdersApi.js" >nul
copy /Y "%PACKAGE_ROOT%\frontend-react\src\pages\ordenes\OrdenDetallePage.jsx" "%PROJECT_ROOT%\frontend-react\src\pages\ordenes\OrdenDetallePage.jsx" >nul

echo [3/5] Copiando verificador y documentación...
copy /Y "%PACKAGE_ROOT%\scripts\verificar_sprint_5_3_1.py" "%PROJECT_ROOT%\scripts\verificar_sprint_5_3_1.py" >nul
copy /Y "%PACKAGE_ROOT%\docs\SPRINT_5_3_1_DIAGNOSTICO.md" "%PROJECT_ROOT%\docs\SPRINT_5_3_1_DIAGNOSTICO.md" >nul

echo [4/5] Compilando y ejecutando pruebas...
pushd "%PROJECT_ROOT%\backend"
call venv\Scripts\activate.bat
python -m compileall app main.py tests
if errorlevel 1 (
    popd
    echo [ERROR] Falló la compilación Python.
    exit /b 1
)

python -m pytest tests\test_work_orders_5_3_1.py -q
if errorlevel 1 (
    popd
    echo [ERROR] Fallaron las pruebas del Sprint 5.3.1.
    exit /b 1
)
popd

echo [5/5] Verificando PostgreSQL...
"%PROJECT_ROOT%\backend\venv\Scripts\python.exe" "%PROJECT_ROOT%\scripts\verificar_sprint_5_3_1.py"
if errorlevel 1 (
    echo [ERROR] Falló la verificación final.
    exit /b 1
)

echo.
echo ====================================================================
echo SPRINT 5.3.1 APLICADO CORRECTAMENTE
echo ====================================================================
echo.
echo No se modificaron .git, backend\.env, backend\venv ni node_modules.
exit /b 0
