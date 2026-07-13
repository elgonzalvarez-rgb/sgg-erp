@echo off
setlocal
cd /d "%~dp0..\backend"
if not exist venv\Scripts\python.exe (
  echo [ERROR] No existe el entorno virtual backend\venv.
  echo Ejecuta primero scripts\instalar_local.bat
  pause
  exit /b 1
)
call venv\Scripts\activate.bat
python -m uvicorn main:app --reload
