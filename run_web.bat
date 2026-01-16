@echo off
chcp 65001 >nul
echo Starting web interface...
echo.
python -m streamlit run web\streamlit_app.py
pause
