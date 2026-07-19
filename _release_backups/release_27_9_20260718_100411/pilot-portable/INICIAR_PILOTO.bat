@echo off
title SGG 27.9 - Iniciar piloto portatil
cd /d "%~dp0.."
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0iniciar_piloto.ps1"
pause
