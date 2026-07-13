@echo off
title Instalador SGG
color 0A

echo ===============================================
echo          INSTALADOR DEL PROYECTO SGG
echo ===============================================
echo.

echo Creando estructura de carpetas...

REM ===========================
REM CARPETAS PRINCIPALES
REM ===========================
mkdir backend
mkdir frontend
mkdir database
mkdir docs
mkdir tests

REM ===========================
REM BACKEND
REM ===========================
mkdir backend\app
mkdir backend\app\config
mkdir backend\app\database
mkdir backend\app\models
mkdir backend\app\routes
mkdir backend\app\schemas
mkdir backend\app\services
mkdir backend\app\utils

REM ===========================
REM FRONTEND
REM ===========================
mkdir frontend\css
mkdir frontend\css\components
mkdir frontend\js
mkdir frontend\js\modules
mkdir frontend\img
mkdir frontend\pages

REM ===========================
REM DATABASE
REM ===========================
mkdir database\scripts
mkdir database\backup
mkdir database\seed

echo.
echo Creando archivos...

type nul > backend\main.py
type nul > backend\.env
type nul > backend\requirements.txt

type nul > backend\app\__init__.py
type nul > backend\app\config\__init__.py
type nul > backend\app\database\__init__.py
type nul > backend\app\models\__init__.py
type nul > backend\app\routes\__init__.py
type nul > backend\app\schemas\__init__.py
type nul > backend\app\services\__init__.py
type nul > backend\app\utils\__init__.py

type nul > database\scripts\01_modelo.sql
type nul > database\scripts\02_datos_prueba.sql

type nul > README.md
type nul > .gitignore

echo.
echo ===============================================
echo Creando entorno virtual...
echo ===============================================

cd backend

python -m venv venv

call venv\Scripts\activate

echo.
echo Instalando dependencias...

pip install fastapi
pip install uvicorn
pip install psycopg2-binary
pip install python-dotenv
pip install pydantic

pip freeze > requirements.txt

echo.
echo ===============================================
echo INSTALACION TERMINADA
echo ===============================================
echo.

echo Ejecuta luego:

echo.
echo cd backend
echo venv\Scripts\activate
echo uvicorn main:app --reload
echo.

pause