@echo off
echo ========================================
echo    DOMIN - Build Executable
echo ========================================
echo.

echo [1/3] Kiem tra PyInstaller va Python...
REM Kiem tra python co hoat dong khong
python --version >nul 2>&1
if errorlevel 1 (
    REM Neu python khong hoat dong, thu dung py launcher
    py --version >nul 2>&1
    if errorlevel 1 (
        echo LOI: Khong tim thay Python! Vui long cai dat Python truoc.
        pause
        exit /b 1
    )
    set PYTHON_CMD=py
) else (
    set PYTHON_CMD=python
)

%PYTHON_CMD% -m pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo Dang cai dat PyInstaller...
    %PYTHON_CMD% -m pip install pyinstaller
)

echo [2/3] Dang build file .exe...
echo Qua trinh nay mat khoang 2-5 phut...
echo.

REM Xuat file exe ra Desktop
REM Su dung python -m PyInstaller de dam bao tim thay duoc
%PYTHON_CMD% -m PyInstaller --clean --distpath="%USERPROFILE%\Desktop" build_exe.spec

echo.
echo [3/3] Hoan tat!
echo.
echo File exe nam tai: %USERPROFILE%\Desktop\DoMinfinal.exe
echo.
pause
