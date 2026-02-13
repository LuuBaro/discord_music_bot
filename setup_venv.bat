@echo off
REM Tao venv va cai dependency - chay 1 lan khi moi clone/cai project
cd /d "%~dp0"
if exist venv\Scripts\activate.bat (
    echo Venv da ton tai. De cai lai: xoa thu muc venv roi chay lai file nay.
    goto :run
)
echo Dang tao venv...
py -m venv venv
if errorlevel 1 (
    echo Loi tao venv. Thu: python -m venv venv
    pause
    exit /b 1
)
:run
call venv\Scripts\activate.bat
echo Dang cai package...
pip install -r requirements.txt
if errorlevel 1 (
    echo Loi cai package.
    pause
    exit /b 1
)
echo Xong. Chay bot bang: run.bat hoac "venv\Scripts\activate" roi "python bot.py"
pause
