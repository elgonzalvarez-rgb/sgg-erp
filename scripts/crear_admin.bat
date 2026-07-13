@echo off
setlocal
cd /d "%~dp0..\backend"
if not exist venv\Scripts\python.exe (
  echo [ERROR] Ejecuta primero scripts\instalar_local.bat
  pause
  exit /b 1
)
set /p CORREO=Correo del administrador: 
set /p NOMBRE=Nombre del administrador: 
set /p PASSWORD=Contrasena (minimo 8 caracteres): 
call venv\Scripts\activate.bat
python scripts\crear_admin.py --correo "%CORREO%" --nombre "%NOMBRE%" --password "%PASSWORD%"
pause
