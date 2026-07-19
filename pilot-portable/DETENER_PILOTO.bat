@echo off
title SGG 27.9 - Detener piloto portatil
cd /d "%~dp0.."
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0detener_piloto.ps1"
pause
