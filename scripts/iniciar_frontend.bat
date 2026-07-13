@echo off
setlocal
cd /d "%~dp0..\frontend-react"
if not exist node_modules (
  echo [ERROR] No existe node_modules.
  echo Ejecuta primero scripts\instalar_local.bat
  pause
  exit /b 1
)
npm run dev
