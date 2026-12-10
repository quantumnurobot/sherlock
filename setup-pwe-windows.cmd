@echo off
REM PWE Search Confident: one-time setup for Windows. Double-click this file.
setlocal
cd /d "%~dp0"
echo.
echo === PWE Search Confident setup ===
echo.
py -3.12 --version >nul 2>&1
if errorlevel 1 (
  echo Python 3.12 was not found. Install it from https://www.python.org/downloads/release/python-3120/
  echo then double-click this file again.
  pause
  exit /b 1
)
echo [1/3] Installing the username search (Sherlock)...
py -3.12 -m pip install --upgrade pip >nul 2>&1
py -3.12 -m pip install . || goto :fail
echo [2/3] Installing the email search (holehe)...
py -3.12 -m pip install holehe || goto :fail
echo [3/3] Creating shortcuts on your Desktop and Start menu...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$root='%~dp0'; $pyw=(Get-Command pyw -ErrorAction Stop).Source;" ^
  "$sh=New-Object -ComObject WScript.Shell;" ^
  "foreach($dir in @([Environment]::GetFolderPath('Desktop'), (Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs'))){" ^
  "  $l=$sh.CreateShortcut((Join-Path $dir 'PWE Search Confident.lnk'));" ^
  "  $l.TargetPath=$pyw; $l.Arguments='-3.12 \"'+$root+'pwe\pwe_gui.py\"'; $l.WorkingDirectory=$root;" ^
  "  $l.Description='PWE Search Confident'; $l.Save() }" || goto :fail
echo.
echo Done! Look on your Desktop for "PWE Search Confident" and double-click it.
echo (Phone and name searches need two extra downloads: see pwe\README.md.)
echo.
pause
exit /b 0
:fail
echo.
echo Something went wrong. Copy the text above and send it to Claude.
pause
exit /b 1
