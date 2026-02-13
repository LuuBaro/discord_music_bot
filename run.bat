@echo off
REM Chay bot (tu dong kich hoat venv)
cd /d "%~dp0"
if not exist venv\Scripts\activate.bat (
    echo Chua co venv. Chay setup_venv.bat truoc.
    pause
    exit /b 1
)
call venv\Scripts\activate.bat
python bot.py
pause
