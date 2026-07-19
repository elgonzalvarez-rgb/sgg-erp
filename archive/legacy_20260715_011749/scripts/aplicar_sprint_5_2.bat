@echo off
setlocal
cd /d "%~dp0.."

echo ==============================================
echo SGG ERP - APLICAR SPRINT 5.2
echo ==============================================

backend\venv\Scripts\python.exe -m compileall backend\app backend\main.py
if errorlevel 1 goto error

backend\venv\Scripts\python.exe scripts\verificar_sprint_5_2.py
if errorlevel 1 goto error

echo.
echo Sprint 5.2 aplicado correctamente.
exit /b 0

:error
echo.
echo [ERROR] No fue posible validar Sprint 5.2.
exit /b 1
