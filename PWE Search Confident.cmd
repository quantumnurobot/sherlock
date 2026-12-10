@echo off
REM Double-click to open the PWE Search Confident window (uses Python 3.12).
cd /d "%~dp0"
start "" pyw -3.12 "%~dp0pwe\pwe_gui.py"
