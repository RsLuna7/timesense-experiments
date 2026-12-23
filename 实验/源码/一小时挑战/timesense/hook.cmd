@echo off
"%~dp0..\tools\python\python.exe" -B -X utf8 "%~dp0hook.py" 2>>"%~dp0hook_errors.log"
exit /b 0
