@echo off
setlocal
cd /d "%~dp0"
echo =====================================================
echo SGG SPRINT 30 - INSTALAR Y VERIFICAR
echo =====================================================

set "SGG_ROOT=%~1"
if "%SGG_ROOT%"=="" set "SGG_ROOT=C:\Users\%USERNAME%\Desktop\SGG"

echo Proyecto objetivo: %SGG_ROOT%
echo.

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0INSTALAR_Y_VERIFICAR_SPRINT_30.ps1" -SggRoot "%SGG_ROOT%"
if errorlevel 1 (
    echo.
    echo EL SPRINT 30 NO QUEDO COMPLETADO.
    echo No ejecutes rollback salvo que el instalador indique que alcanzo a copiar archivos.
    pause
    exit /b 1
)
echo.
echo Sprint 30 finalizado correctamente.
pause
