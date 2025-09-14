@echo off
echo Installing Python dependencies...
pip install -r requirements.txt

echo Starting AgriSmart Backend Server...
echo Backend will be available at: http://localhost:8000
echo API Documentation: http://localhost:8000/docs
echo.

python main.py
