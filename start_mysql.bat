@echo off
echo ========================================
echo Starting MySQL Service
echo ========================================
echo.

REM Try common MySQL service names
echo Attempting to start MySQL service...
echo.

net start MySQL80 >nul 2>&1
if %errorlevel% == 0 (
    echo OK MySQL80 service started successfully!
    goto :test
)

net start MySQL >nul 2>&1
if %errorlevel% == 0 (
    echo OK MySQL service started successfully!
    goto :test
)

net start MySQL57 >nul 2>&1
if %errorlevel% == 0 (
    echo OK MySQL57 service started successfully!
    goto :test
)

echo.
echo ERROR: Could not start MySQL service automatically.
echo.
echo Please try one of these methods:
echo.
echo Method 1: Windows Services
echo   1. Press Win+R, type: services.msc
echo   2. Find MySQL service
echo   3. Right-click and select Start
echo.
echo Method 2: Command Line (Run as Administrator)
echo   net start MySQL80
echo   OR
echo   net start MySQL
echo.
echo Method 3: MySQL Command Line
echo   - Open MySQL Command Line Client from Start Menu
echo.
pause
exit /b 1

:test
echo.
echo Testing database connection...
timeout /t 2 >nul
python test_db.py
echo.
pause

