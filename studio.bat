@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Run setup.bat first.
 pause
 exit /b 1
)
set "PATH=%CD%\.venv\Scripts;%PATH%"
:menu
cls
echo REELS WITH AI  /  30 seconds
echo 1  Preview the included AI story
echo 2  Render the reviewed sample
echo 3  Create my first topic draft in work
echo 4  Edit my script
echo 5  Preview with Windows voice
echo 6  Preview with Edge TTS ^(optional install^)
echo 7  Render my reviewed preview
echo 8  Open my export folder
echo 9  Exit
choice /c 123456789 /n
if errorlevel 9 exit /b
if errorlevel 8 goto folder
if errorlevel 7 goto render
if errorlevel 6 goto edge
if errorlevel 5 goto offline
if errorlevel 4 goto edit
if errorlevel 3 goto draft
if errorlevel 2 goto samplefinal
python reel.py preview sample --engine recorded && start "" "sample\export\preview.mp4"
goto done
:samplefinal
python reel.py render sample && start "" "sample\export\reel.mp4"
goto done
:draft
python reel.py new work
goto done
:edit
if exist work\project.json notepad work\project.json
goto menu
:offline
python reel.py preview work && start "" "work\export\preview.mp4"
goto done
:edge
python reel.py preview work --engine edge && start "" "work\export\preview.mp4"
goto done
:render
python reel.py render work && start "" "work\export\reel.mp4"
goto done
:folder
if exist work\export start "" "work\export"
goto menu
:done
pause
goto menu
