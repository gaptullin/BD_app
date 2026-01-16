@echo off
chcp 65001 >nul
echo Starting API server...
echo.
python api\main.py
pause
