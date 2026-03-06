@echo off
echo ===========================================
echo Starting Smart Infrastructure Monitor
echo ===========================================

echo Installing dependencies...
pip install -r requirements.txt

echo Starting Backend API...
start "Flask Backend" cmd /k "python backend/app.py"

echo Starting Sensor Simulator...
start "Sensor Simulator" cmd /k "timeout /t 5 >nul && python backend/utils/sensor_simulator.py"

echo Starting Frontend Dashboard...
start "Streamlit Frontend" cmd /k "timeout /t 3 >nul && streamlit run frontend/dashboard.py"

echo All services are starting up! Background windows have been opened.
