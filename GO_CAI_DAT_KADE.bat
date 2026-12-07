@echo off
chcp 65001 >nul
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\uninstall-kade-standalone.ps1"
if errorlevel 1 (
    echo [LOI] Go cai dat that bai.
    pause
    exit /b 1
)
echo.
pause