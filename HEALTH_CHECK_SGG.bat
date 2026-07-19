@echo off
setlocal
cd /d "%~dp0"
set "PY=backend\venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" tools\sgg_health\health_check.py "%CD%"
set RC=%ERRORLEVEL%
pause
exit /b %RC%
