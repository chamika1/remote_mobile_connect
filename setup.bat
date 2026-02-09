@echo off
echo ====================================
echo   Phone Controller Setup
echo ====================================
echo.

echo Checking Python installation...
python --version
if %errorlevel% neq 0 (
    echo ERROR: Python not found! Please install Python 3.8 or higher
    pause
    exit /b 1
)

echo.
echo Checking ADB installation...
adb version
if %errorlevel% neq 0 (
    echo WARNING: ADB not found!
    echo Please install Android Platform Tools from:
    echo https://developer.android.com/studio/releases/platform-tools
    echo.
    echo After installation, add ADB to PATH and run this script again.
    pause
    exit /b 1
)

echo.
echo Installing Python dependencies...
pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo ====================================
echo   Setup Complete!
echo ====================================
echo.
echo Next steps:
echo 1. Enable USB Debugging on your phone
echo 2. Connect phone via USB
echo 3. Run: adb tcpip 5555
echo 4. Disconnect USB
echo 5. Run: python phone_controller.py
echo.
pause
