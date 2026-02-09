@echo off
echo ================================================
echo   ADB Installation Guide
echo ================================================
echo.
echo 1. Download Android Platform Tools from:
echo    https://developer.android.com/studio/releases/platform-tools
echo.
echo 2. Look for "Download SDK Platform-Tools for Windows"
echo.
echo 3. Extract the ZIP file to C:\platform-tools
echo.
echo 4. Add to PATH:
echo    - Right-click "This PC" -^> Properties
echo    - Advanced system settings
echo    - Environment Variables
echo    - Under System Variables, find "Path"
echo    - Click Edit -^> New
echo    - Add: C:\platform-tools
echo    - Click OK on all windows
echo.
echo 5. RESTART PowerShell/Command Prompt
echo.
echo 6. Test by running: adb version
echo.
echo ================================================
echo.
echo Opening download page in browser...
start https://developer.android.com/studio/releases/platform-tools
echo.
pause
