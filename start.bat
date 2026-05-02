@echo off
chcp 65001 >nul
echo ========================================
echo    深度搜索系统 - Deep Search System
echo ========================================
echo.
echo 正在启动...
echo.

cd /d "%~dp0"
streamlit run app.py --server.port 8501 --server.headless true

pause
