@echo off
echo ========================================
echo Lost Items Tracking System
echo ========================================
echo.

REM Check for XAMPP PHP
if exist "C:\xampp\php\php.exe" (
    echo Found XAMPP PHP!
    echo Starting server on http://localhost:8000
    echo.
    echo Press Ctrl+C to stop the server
    echo.
    C:\xampp\php\php.exe -S localhost:8000
    goto :end
)

REM Check for WAMP PHP
for /d %%i in (C:\wamp64\bin\php\php*) do (
    if exist "%%i\php.exe" (
        echo Found WAMP PHP!
        echo Starting server on http://localhost:8000
        echo.
        echo Press Ctrl+C to stop the server
        echo.
        "%%i\php.exe" -S localhost:8000
        goto :end
    )
)

REM Check if PHP is in PATH
php -v >nul 2>&1
if %errorlevel% == 0 (
    echo Found PHP in PATH!
    echo Starting server on http://localhost:8000
    echo.
    echo Press Ctrl+C to stop the server
    echo.
    php -S localhost:8000
    goto :end
)

echo.
echo ERROR: PHP not found!
echo.
echo Please install PHP or use one of these options:
echo.
echo Option 1: Install XAMPP from https://www.apachefriends.org/
echo Option 2: Install WAMP from https://www.wampserver.com/
echo Option 3: Install PHP and add it to PATH
echo.
echo After installing, run this script again.
echo.
pause

:end

