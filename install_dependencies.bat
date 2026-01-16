@echo off
chcp 65001 >nul
echo Installing dependencies...
echo.
pip install -r requirements.txt
echo.
echo Dependencies installed!
pause
