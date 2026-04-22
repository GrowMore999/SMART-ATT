@echo off
TITLE Smart Campus Attendance System
echo ==========================================
echo      SMART CAMPUS ATTENDANCE SYSTEM
echo ==========================================
echo.
echo [1/3] Locating Project Folder...
cd /d "%~dp0"

echo [2/3] Activating Virtual Environment...
:: This specific line forces it to use the VENV Python
if exist venv\Scripts\activate (
    call venv\Scripts\activate
) else (
    echo ERROR: Virtual Environment 'venv' not found!
    echo Please make sure the 'venv' folder is in this directory.
    pause
    exit
)

echo [3/3] Launching App...
:: We use 'python -m streamlit' to ensure we use the venv's python
python -m streamlit run app.py

pause