@echo off
setlocal
set "PROJECT=%~1"
if "%PROJECT%"=="" set "PROJECT=C:\Users\elgon\Desktop\SGG"
python "%~dp0rollback.py" "%PROJECT%"
exit /b %errorlevel%
