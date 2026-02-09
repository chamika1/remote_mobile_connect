@echo off
echo ================================================
echo   Android Phone Driver Check
echo ================================================
echo.
echo Checking if phone is visible to Windows...
echo.

REM List USB devices
echo Connected USB Devices:
wmic path Win32_USBControllerDevice get Dependent | findstr /i "USB"

echo.
echo ================================================
echo.
echo If you don't see your phone listed above:
echo.
echo 1. Install phone manufacturer's USB drivers:
echo    - Samsung: Samsung USB Driver
echo    - Xiaomi: Mi USB Driver  
echo    - OnePlus: OnePlus USB Drivers
echo.
echo 2. Or install Google USB Driver:
echo    https://developer.android.com/studio/run/win-usb
echo.
echo 3. After installing, restart computer and try again
echo.
echo ================================================
pause
