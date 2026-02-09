@echo off
echo ================================================
echo   Universal ADB Driver Installation
echo ================================================
echo.
echo This will help Windows recognize your Android phone
echo.
echo STEPS:
echo.
echo 1. Download Universal ADB Driver from:
echo    https://adb.clockworkmod.com/
echo.
echo 2. Click "Download Universal ADB Driver"
echo.
echo 3. Extract and run "UniversalAdbDriverSetup.msi"
echo.
echo 4. Follow installation wizard
echo.
echo 5. Unplug and replug your phone
echo.
echo 6. Try "adb devices" again
echo.
echo ================================================
echo Opening download page...
start https://adb.clockworkmod.com/
echo.
echo After installing, press any key to test connection...
pause
echo.
echo Testing ADB connection...
adb kill-server
adb start-server
timeout /t 2 /nobreak >nul
adb devices
echo.
pause
