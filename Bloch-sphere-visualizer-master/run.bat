@echo off
setlocal enableextensions

echo.
echo ==========================================
echo   Quantum Bloch Sphere Dev Launcher
echo ==========================================
echo.

REM Get absolute path of this script's folder
set "SCRIPT_DIR=%~dp0"

echo [1/4] Initializing environment...
if exist "%SCRIPT_DIR%.venv\Scripts\activate.bat" (
    echo      Found virtual environment at .venv\Scripts\activate.bat
) else (
    echo      No local virtual environment detected. System Python will be used.
)

echo.
echo [2/4] Launching Streamlit backend on http://localhost:8501
if exist "%SCRIPT_DIR%.venv\Scripts\activate.bat" (
    start "Streamlit Backend" cmd /k cd /d "%SCRIPT_DIR%streamlit-app" ^&^& call "%SCRIPT_DIR%.venv\Scripts\activate.bat" ^&^& streamlit run app.py --server.headless true
) else (
    start "Streamlit Backend" cmd /k cd /d "%SCRIPT_DIR%streamlit-app" ^&^& streamlit run app.py --server.headless true
)

echo      Streamlit backend started. Waiting for services to warm up...

echo.
echo [3/4] Launching React landing page on http://localhost:3000
start "React Landing" cmd /k cd /d "%SCRIPT_DIR%landing-page" ^&^& set BROWSER=none ^&^& npm start

echo      React development server starting...

echo.
echo [4/4] Opening landing page once servers are live
timeout /t 5 /nobreak >nul
start "" "http://localhost:3000"

echo.
echo All services launching in their own terminals:
echo   • Streamlit backend  -> http://localhost:8501 (headless, no auto-browser)
echo   • React landing page -> http://localhost:3000
echo.
echo Close this window after both terminals are running as expected.
echo.
pause
endlocal
