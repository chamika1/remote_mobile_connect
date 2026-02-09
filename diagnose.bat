@echo off
echo ================================================
echo   ADB Connection Diagnostic Tool
echo ================================================
echo.
echo Running diagnostics...
echo.

echo [1/6] Checking if ADB is installed...
where adb >nul 2>&1
if %errorlevel% equ 0 (
    echo     ✓ ADB found
    adb version | findstr /i "version"
) else (
    echo     ✗ ADB not found in PATH
    goto :end
)

echo.
echo [2/6] Checking ADB server status...
adb kill-server 2>nul
adb start-server 2>nul
echo     ✓ ADB server started

echo.
echo [3/6] Listing connected devices...
adb devices -l
echo.

echo [4/6] Checking USB devices in Windows...
powershell -Command "Get-PnpDevice -Class USB | Where-Object {$_.Status -eq 'OK'} | Select-Object FriendlyName"

echo.
echo [5/6] Checking for Android devices in Device Manager...
powershell -Command "Get-PnpDevice | Where-Object {$_.FriendlyName -like '*Android*' -or $_.FriendlyName -like '*ADB*'} | Select-Object Status, FriendlyName"

echo.
echo [6/6] Checking for unknown devices (may be your phone)...
powershell -Command "Get-PnpDevice | Where-Object {$_.Status -eq 'Error' -or $_.Status -eq 'Unknown'} | Select-Object Status, FriendlyName"

echo.
echo ================================================
echo   Diagnostic Complete
echo ================================================
echo.
echo INTERPRETATION:
echo.
echo ✓ If you see your device ID in "adb devices":
echo    - Everything is working! Proceed with setup.
echo.
echo ✗ If "adb devices" shows nothing:
echo    - Install Universal ADB Driver
echo    - Update driver in Device Manager
echo    - Try different USB cable
echo.
echo ⚠ If device shows "unauthorized":
echo    - Check phone screen for authorization popup
echo    - Click "Always allow from this computer"
echo.
echo ================================================
pause

:end
