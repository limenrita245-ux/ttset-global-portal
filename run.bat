@echo off
REM TTSET Global Portal - Run Script
REM Requires Python 3.12 installed and in PATH

echo Installing/setting up virtual environment...
py -m venv staffvenv

echo Activating venv...
call staffvenv\Scripts\activate.bat

echo Installing dependencies...
pip install -r requirements.txt

echo Starting Flask server...
py app.py

pause
