@echo off
setlocal
cd /d "%~dp0.."

echo ========================================
echo SGG ERP - INSTALACION LOCAL
echo ========================================

if not exist backend\.env (
  copy backend\.env.example backend\.env >nul
  echo [OK] Se creo backend\.env
  echo [IMPORTANTE] Edita DB_PASSWORD y SECRET_KEY antes de iniciar.
)

cd backend
if not exist venv\Scripts\python.exe (
  python -m venv venv || goto :error
)
call venv\Scripts\activate.bat
python -m pip install --upgrade pip || goto :error
pip install -r requirements.txt || goto :error
cd ..\frontend-react
npm install || goto :error

echo.
echo [OK] Instalacion terminada.
echo 1. Edita backend\.env
 echo 2. Ejecuta alembic upgrade head desde backend
 echo 3. Crea el admin con scripts\crear_admin.bat
 echo 4. Abre scripts\iniciar_backend.bat y scripts\iniciar_frontend.bat
pause
exit /b 0

:error
echo.
echo [ERROR] La instalacion no termino correctamente.
pause
exit /b 1
