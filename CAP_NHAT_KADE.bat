@echo off
chcp 65001 >nul
setlocal
pushd "%~dp0"
echo [1/2] Dang cap nhat tu Git (git pull --ff-only)...
git pull --ff-only
if errorlevel 1 (
    echo [CANH BAO] Khong the git pull tu dong.
    popd
    pause
    exit /b 1
)
echo [2/2] Dang chay trinh cai dat / hot-swap KADE Standalone...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\install-kade-standalone.ps1"
set EXITCODE=%ERRORLEVEL%
popd
if not "%EXITCODE%"=="0" (
    echo [LOI] Cap nhat that bai.
    pause
    exit /b %EXITCODE%
)
echo.
pause