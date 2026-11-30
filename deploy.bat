@echo off
:: Line-Bol Application Deployment Script (Windows)
echo ==========================================
echo Line-Bol: Telugu Voice Reporting System
echo ==========================================

:: Phase 1: Install Backend Dependencies
echo.
echo [Phase 1] Installing Backend Dependencies...
cd src\api
python -m venv venv
call venv\Scripts\activate
pip install fastapi uvicorn
deactivate
cd ..\..\..

:: Phase 2: Install Frontend Dependencies
echo.
echo [Phase 2] Installing Frontend Dependencies...
cd src\frontend
npm install
cd ..\..\..

:: Phase 3: Setup Environment Variables
echo.
echo [Phase 3] Setting up Environment Variables...
if not exist .env copy .env.example .env
echo "Please edit .env with your API keys:"
echo "  - GEMINI_API_KEY"
echo "  - SARVAM_STT_API_KEY"
echo "  - SARVAM_TTS_API_KEY"
pause

:: Phase 4: Start the Application
echo.
echo [Phase 4] Starting Line-Bol Application...
echo.
echo "Starting FastAPI Backend..."
cd src\api
call venv\Scripts\activate
python -m uvicorn api.main:app --reload --port 8000
deactivate

echo.
echo "Starting React Frontend (new terminal)..."
echo "cd src\frontend && npm run dev"
echo.
echo ==========================================
echo Deployment Complete!
echo ==========================================
echo Access the application at:
echo - Frontend: http://localhost:5173
echo - API Docs: http://localhost:8000/docs
echo ==========================================