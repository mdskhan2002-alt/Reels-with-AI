@echo off
setlocal
cd /d "%~dp0"
where ffmpeg >nul 2>nul
if errorlevel 1 (
 echo Install FFmpeg and add its bin directory to PATH. See README.md.
 pause
 exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
 py -3.11 -m venv .venv
 if errorlevel 1 goto failed
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
".venv\Scripts\python.exe" reel.py doctor
echo Ready. Open studio.bat
pause
exit /b 0
:failed
echo Setup failed. Check Python 3.11 and your internet connection.
pause
exit /b 1
