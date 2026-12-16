@echo off
chcp 65001 >nul
title NOVA - Automated Tests (33 checks)
cd /d "%~dp0"

python -m unittest test_suite
if errorlevel 1 goto fail
echo.
echo ALL TESTS PASSED - see "OK" above.
goto done

:fail
echo.
echo Something went wrong - read the messages above.

:done
echo.
pause
