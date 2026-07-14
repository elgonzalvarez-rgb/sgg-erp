@echo off
setlocal
cd /d "%~dp0..\backend"
if not exist "venv\Scripts\python.exe" (
  echo [ERROR] No existe backend\venv.
  exit /b 1
)
call venv\Scripts\activate.bat
python -m compileall app main.py
if errorlevel 1 exit /b 1
cd /d "%~dp0.."
python scripts\verificar_sprint_5_1.py
if errorlevel 1 exit /b 1
echo.
echo Sprint 5.1 instalado y verificado.
endlocal
