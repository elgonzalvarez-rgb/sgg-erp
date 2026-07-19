@echo off
title SGG 27.9 - Instalar piloto portatil
cd /d "%~dp0.."
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0instalar_piloto.ps1"
pause
