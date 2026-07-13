@echo off
setlocal
cd /d "%~dp0..\backend"

if not exist "venv\Scripts\python.exe" (
  echo [ERROR] No existe backend\venv. Ejecuta primero scripts\instalar_local.bat
  pause
  exit /b 1
)

call venv\Scripts\activate.bat
if errorlevel 1 exit /b 1

python -m alembic upgrade head
if errorlevel 1 (
  echo [ERROR] La migracion RBAC no pudo completarse.
  pause
  exit /b 1
)

python scripts\verificar_rbac.py
if errorlevel 1 (
  echo [ERROR] La verificacion RBAC fallo.
  pause
  exit /b 1
)

echo.
echo Sprint 2.2 aplicado correctamente.
echo Cierra sesion en React y vuelve a ingresar.
pause
