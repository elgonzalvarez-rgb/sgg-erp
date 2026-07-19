@echo off
setlocal
cd /d "%~dp0..\backend"
if not exist "venv\Scripts\python.exe" (
  echo [ERROR] No existe backend\venv. Ejecuta primero la instalacion local.
  pause
  exit /b 1
)
call venv\Scripts\activate.bat
python -m alembic upgrade 20260713_0002
if errorlevel 1 goto :error
python scripts\verificar_receptions.py
if errorlevel 1 goto :error
echo.
echo Sprint 4.1 aplicado correctamente.
pause
exit /b 0
:error
echo.
echo [ERROR] No fue posible aplicar Sprint 4.1.
pause
exit /b 1
