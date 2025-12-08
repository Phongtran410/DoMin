@echo off
echo ========================================
echo    DOMIN - Build Executable
echo ========================================
echo.

echo [1/3] Kiem tra PyInstaller...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo Dang cai dat PyInstaller...
    pip install pyinstaller
)

echo [2/3] Dang build file .exe...
echo Qua trinh nay mat khoang 2-5 phut...
echo.

pyinstaller --clean build_exe.spec

echo.
echo [3/3] Hoan tat!
echo.
echo File exe nam tai: dist\DoMin.exe
echo.
pause
