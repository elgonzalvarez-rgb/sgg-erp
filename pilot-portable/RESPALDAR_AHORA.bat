@echo off
title SGG 27.9 - Respaldo del piloto
cd /d "%~dp0.."
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0respaldar_piloto.ps1"
pause
