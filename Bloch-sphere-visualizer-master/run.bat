
@echo off
echo.
echo ==========================================
echo   Quantum Bloch Sphere Dev Launcher
echo ==========================================
echo.

REM Get absolute path of this script’s folder
set SCRIPT_DIR=%~dp0

REM --- Streamlit ---
echo [1/2] Launching Streamlit backend on http://localhost:8501 ...
start "Streamlit App" cmd /k "cd /d \"%SCRIPT_DIR%streamlit-app\" && call .venv\Scripts\activate && streamlit run app.py"

REM --- React ---
echo [2/2] Launching React landing page on http://localhost:3000 ...
start "React Landing" cmd /k "cd /d \"%SCRIPT_DIR%landing-page\" && npm start"

echo.
echo Both servers are starting in separate terminals:
echo   • Streamlit -> http://localhost:8501
echo   • React     -> http://localhost:3000
echo.

timeout /t 3 /nobreak >nul

start "" "http://localhost:8501"
start "" "http://localhost:3000"

pause
