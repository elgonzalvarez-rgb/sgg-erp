@echo off
setlocal
set "PROJECT=%~1"
if "%PROJECT%"=="" set "PROJECT=C:\Users\elgon\Desktop\SGG"
python "%~dp0install.py" "%PROJECT%" --force
exit /b %errorlevel%
