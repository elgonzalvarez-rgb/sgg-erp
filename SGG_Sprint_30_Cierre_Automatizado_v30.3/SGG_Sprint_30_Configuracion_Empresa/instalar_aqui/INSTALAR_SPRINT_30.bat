@echo off
setlocal
cd /d "%~dp0..\.."
echo =====================================================
echo SGG SPRINT 30 - CONFIGURACION EMPRESA Y SUCURSALES
echo =====================================================
python "%~dp0..\scripts\instalar_sprint_30.py" "%cd%"
if errorlevel 1 (
  echo.
  echo INSTALACION DETENIDA. No se aplicaron cambios completos.
  pause
  exit /b 1
)
echo.
echo Archivos instalados. Revisa GUIA_INSTALACION.md para migracion y ruta frontend.
pause
