@echo off
chcp 65001 >nul
echo ========================================
echo Starting ORVI Risk Project
echo ========================================
echo.

echo Step 1: Creating test data...
python setup_data.py
if errorlevel 1 (
    echo Error creating data. Check if dependencies are installed.
    pause
    exit /b 1
)

echo.
echo Step 2: Starting API server...
start "API Server" cmd /k "python api\main.py"

timeout /t 3 /nobreak >nul

echo.
echo Step 3: Starting web interface...
start "Web Interface" cmd /k "python -m streamlit run web\streamlit_app.py"

echo.
echo ========================================
echo Project started!
echo ========================================
echo.
echo Services:
echo   - API: http://localhost:8000
echo   - API Docs: http://localhost:8000/docs
echo   - Web Interface: http://localhost:8501
echo.
echo Press any key to exit this window (services will continue running)
pause >nul
