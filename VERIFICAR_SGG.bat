@echo off
setlocal
cd /d "%~dp0"
set "PY=backend\venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" tools\sgg_health\verify.py "%CD%"
set RC=%ERRORLEVEL%
echo.
if %RC%==0 (echo [OK] Verificacion SGG completada.) else (echo [ERROR] La verificacion encontro problemas.)
pause
exit /b %RC%
