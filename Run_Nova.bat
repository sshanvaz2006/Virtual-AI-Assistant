@echo off
chcp 65001 >nul
title NOVA - Virtual AI Assistant
cd /d "%~dp0"

python --version >nul 2>nul
if not errorlevel 1 goto run_python
py --version >nul 2>nul
if not errorlevel 1 goto run_py

echo.
echo Python was not found on this computer.
echo.
echo 1. Go to https://www.python.org/downloads/
echo 2. Download and install Python 3
echo 3. IMPORTANT: tick "Add python.exe to PATH" during installation
echo 4. Close this window and double-click Run_Nova.bat again
echo.
pause
exit /b 1

:run_python
python main.py
goto done

:run_py
py main.py

:done
echo.
pause
