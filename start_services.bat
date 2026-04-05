@echo off
echo ============================================================
echo OAUTH TOKEN ABUSE DETECTION SYSTEM
echo ============================================================
echo.
echo Starting services...
echo.

echo Starting User Web Application (Port 5000)...
start "User Web Application" cmd /k "cd web_app && python app.py"

timeout /t 3 /nobreak >nul

echo Starting Security Dashboard (Port 5001)...
start "Security Dashboard" cmd /k "cd dashboard && python dashboard_app.py"

timeout /t 3 /nobreak >nul

echo.
echo ============================================================
echo SERVICES STARTED
echo ============================================================
echo.
echo User Web Application:     http://localhost:5000
echo Security Dashboard:       http://localhost:5001/dashboard
echo.
echo Press any key to open both URLs in browser...
pause >nul

start http://localhost:5000
start http://localhost:5001/dashboard

echo.
echo To stop services, close the terminal windows.
echo.
