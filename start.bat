@echo off
echo ====================================
echo SentinelCore - Startup Script
echo ====================================
echo.

REM Generate encryption key if not exists
echo [1/3] Checking encryption key...
python generate_key.py
echo.

REM Start the FastAPI server
echo [2/3] Starting SentinelCore backend...
echo Server will be available at: http://localhost:8000
echo API Documentation: http://localhost:8000/docs
echo.

python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
