@echo off
chcp 65001 >nul
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\install-kade-standalone.ps1"
if errorlevel 1 (
    echo [LOI] Cai dat that bai.
    pause
    exit /b 1
)
echo.
pause