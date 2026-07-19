@echo off
cd /d "%~dp0..\.."
python "%~dp0rollback_sprint_30.py" "%cd%"
pause
