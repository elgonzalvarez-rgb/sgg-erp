@echo off
setlocal
title SGG 27.9.5.3 - Iniciar piloto estable
cd /d "%~dp0"
set "ROOT=%~dp0.."
set "PYTHON=%ROOT%\backend\venv\Scripts\python.exe"
set "SERVER=%~dp0pilot_server.py"

if not exist "%PYTHON%" (
  echo ERROR: No se encontro el Python del backend.
  pause
  exit /b 1
)

if not exist "%ROOT%\frontend-react\dist\index.html" (
  echo ERROR: No existe la compilacion del frontend.
  pause
  exit /b 1
)

where tailscale.exe >nul 2>&1
if errorlevel 1 (
  echo ERROR: Tailscale no esta instalado.
  pause
  exit /b 1
)

start "SGG Pilot Stable Server" /D "%ROOT%\backend" "%PYTHON%" "%SERVER%"

echo Esperando servidor SGG en 127.0.0.1:4173...
for /L %%I in (1,1,20) do (
  curl.exe -fsS http://127.0.0.1:4173/api/health >nul 2>&1 && goto ready
  timeout /t 1 /nobreak >nul
)

echo ERROR: SGG no inicio. Revisa la ventana SGG Pilot Stable Server.
pause
exit /b 1

:ready
tailscale.exe serve --https=443 http://127.0.0.1:4173
if errorlevel 1 (
  echo ERROR: No fue posible configurar Tailscale Serve.
  pause
  exit /b 1
)

echo.
echo SGG esta operativo en el PC y la red privada.
tailscale.exe serve status
echo.
echo Usa la misma direccion HTTPS en el telefono.
pause
exit /b 0
