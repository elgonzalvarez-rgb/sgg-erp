@echo off
title SGG 27.9 - Verificar piloto
cd /d "%~dp0.."
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0verificar_piloto.ps1"
pause
