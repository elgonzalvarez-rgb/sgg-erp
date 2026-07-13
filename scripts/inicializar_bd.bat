@echo off
setlocal
cd /d "%~dp0..\backend"
if not exist venv\Scripts\python.exe (
  echo [ERROR] Ejecuta primero scripts\instalar_local.bat
  pause
  exit /b 1
)
call venv\Scripts\activate.bat
python scripts\inicializar_bd.py
pause
