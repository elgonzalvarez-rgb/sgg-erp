@echo off
setlocal EnableExtensions

set "SOURCE=%~dp0"
set "TARGET=%~1"

if "%TARGET%"=="" set "TARGET=C:\Users\elgon\Desktop\SGG"

if not exist "%TARGET%\backend\main.py" (
    echo [ERROR] No se encontro el proyecto SGG en:
    echo %TARGET%
    echo.
    echo Uso:
    echo APLICAR_PATCH_5_2.bat C:\ruta\al\SGG
    exit /b 1
)

set "STAMP=%DATE:~-4%%DATE:~3,2%%DATE:~0,2%_%TIME:~0,2%%TIME:~3,2%%TIME:~6,2%"
set "STAMP=%STAMP: =0%"
set "BACKUP=%TARGET%\backups\patch_5_2_%STAMP%"

mkdir "%BACKUP%\backend\app\modules\work_orders" >nul 2>&1
mkdir "%BACKUP%\frontend-react\src\api" >nul 2>&1
mkdir "%BACKUP%\frontend-react\src\pages\ordenes" >nul 2>&1

copy /Y "%TARGET%\backend\main.py" "%BACKUP%\backend\main.py" >nul
copy /Y "%TARGET%\backend\app\modules\work_orders\api.py" "%BACKUP%\backend\app\modules\work_orders\api.py" >nul
copy /Y "%TARGET%\backend\app\modules\work_orders\repository.py" "%BACKUP%\backend\app\modules\work_orders\repository.py" >nul
copy /Y "%TARGET%\backend\app\modules\work_orders\schemas.py" "%BACKUP%\backend\app\modules\work_orders\schemas.py" >nul
copy /Y "%TARGET%\backend\app\modules\work_orders\service.py" "%BACKUP%\backend\app\modules\work_orders\service.py" >nul
copy /Y "%TARGET%\frontend-react\src\api\workOrdersApi.js" "%BACKUP%\frontend-react\src\api\workOrdersApi.js" >nul
copy /Y "%TARGET%\frontend-react\src\pages\ordenes\OrdenDetallePage.jsx" "%BACKUP%\frontend-react\src\pages\ordenes\OrdenDetallePage.jsx" >nul

echo [OK] Respaldo creado en:
echo %BACKUP%

copy /Y "%SOURCE%backend\main.py" "%TARGET%\backend\main.py" >nul
copy /Y "%SOURCE%backend\app\modules\work_orders\api.py" "%TARGET%\backend\app\modules\work_orders\api.py" >nul
copy /Y "%SOURCE%backend\app\modules\work_orders\repository.py" "%TARGET%\backend\app\modules\work_orders\repository.py" >nul
copy /Y "%SOURCE%backend\app\modules\work_orders\schemas.py" "%TARGET%\backend\app\modules\work_orders\schemas.py" >nul
copy /Y "%SOURCE%backend\app\modules\work_orders\service.py" "%TARGET%\backend\app\modules\work_orders\service.py" >nul
copy /Y "%SOURCE%frontend-react\src\api\workOrdersApi.js" "%TARGET%\frontend-react\src\api\workOrdersApi.js" >nul
copy /Y "%SOURCE%frontend-react\src\pages\ordenes\OrdenDetallePage.jsx" "%TARGET%\frontend-react\src\pages\ordenes\OrdenDetallePage.jsx" >nul
copy /Y "%SOURCE%scripts\verificar_patch_5_2.py" "%TARGET%\scripts\verificar_patch_5_2.py" >nul

echo [OK] Archivos actualizados.

if not exist "%TARGET%\backend\venv\Scripts\python.exe" (
    echo [ERROR] No existe el entorno virtual del backend.
    exit /b 1
)

pushd "%TARGET%\backend"
"venv\Scripts\python.exe" -m compileall app main.py
if errorlevel 1 (
    popd
    echo [ERROR] Fallo la compilacion Python.
    exit /b 1
)
popd

pushd "%TARGET%"
"backend\venv\Scripts\python.exe" "scripts\verificar_patch_5_2.py"
if errorlevel 1 (
    popd
    echo [ERROR] Fallo la verificacion del patch.
    exit /b 1
)
popd

echo.
echo ============================================================
echo PATCH 5.2 APLICADO CORRECTAMENTE
echo ============================================================
echo 1. Inicia backend:  cd /d %TARGET%\backend
 echo    venv\Scripts\activate.bat
 echo    python -m uvicorn main:app --reload
 echo 2. Inicia frontend: cd /d %TARGET%\frontend-react
 echo    npm run dev
 echo 3. Cierra sesion e ingresa nuevamente para renovar el token.
echo.
exit /b 0
