@echo off
echo ====================================
echo   Phone Controller - USB Setup
echo ====================================
echo.

echo Step 1: Checking if phone is connected via USB...
adb devices
echo.

echo Step 2: Enabling ADB over WiFi (port 5555)...
adb tcpip 5555

if %errorlevel% neq 0 (
    echo ERROR: Failed to enable WiFi mode
    echo.
    echo Make sure:
    echo - Phone is connected via USB
    echo - USB Debugging is enabled
    echo - You approved the debugging prompt on phone
    pause
    exit /b 1
)

echo.
echo SUCCESS! ADB over WiFi enabled.
echo.
echo ====================================
echo   Next Steps:
echo ====================================
echo.
echo 1. Disconnect USB cable
echo 2. Find phone's IP address:
echo    - Go to Settings ^> About Phone ^> Status
echo    - Note the "IP Address"
echo.
echo 3. Run: python phone_controller.py
echo 4. Click "Connect Phone"
echo 5. Enter your phone's IP address
echo.
pause
