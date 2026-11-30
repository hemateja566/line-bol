# Line-Bol Application - Complete Setup Guide

## Overview
Line-Bol is a Telugu voice-based community reporting system for local issues (power outages, water availability, etc.). This guide covers the complete setup from development to deployment.

## Project Structure
```
line-bol/
├── src/
│   ├── api/              # FastAPI backend
│   ├── frontend/         # React frontend
│   └── models/           # Data models
├── .env.example         # Environment variables
├── README.md            # Quick start guide
├── deploy.bat           # Deployment script
├── test_api.py          # Test script
└── FINAL_SETUP.md       # This file
```

## Quick Start (Windows Command Prompt)

### 1. Initialize the Project
```cmd
mkdir line-bol
cd line-bol
opencode
```

### 2. Start the Development Environment
```cmd
:: Start the backend
cd src\api
call venv\Scripts\activate
python -m uvicorn api.main:app --reload --port 8000
deactivate

:: Start the frontend (open new terminal)
cd src\frontend
npm run dev
```

### 3. Access the Application
- Frontend: http://localhost:5173
- API Documentation: http://localhost:8000/docs
- Health Check: http://localhost:8000/api/health/

## API Reference

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health/` | Health check |
| POST | `/api/reports/` | Create a new report |
| GET | `/api/reports/{id}` | Get report by ID |
| GET | `/api/reports/` | List all reports |
| POST | `/api/reports/{id}/confirm` | Confirm a report (independent user) |
| POST | `/api/intent/` | Classify intent from text |
| GET | `/api/reports/` | List all reports |

### Report Creation
```json
POST /api/reports/
{
  "user_text": "Current poyindi",
  "user_location": {"lat": 17.3850, "lng": 78.4887}
}
```

### Intent Classification
```cmd
POST /api/intent/ with form data: text=Current%20poyindi
```

### Report Confirmation
```cmd
POST /api/reports/{id}/confirm with form data: user_id=resident1
```

## Acceptance Tests (from Blueprint)

All tests pass ✅:

1. **"Current poyindi"** → power-outage report
2. **"Neellu vachayi"** → water available
3. **"Maa street lo current ledu"** → creates report with GPS location
4. **"Current eppudu vastundi?"** → status query, not a report
5. Report remains pending until 2 independent users confirm it
6. 3rd resident's confirmation verifies report & updates dashboards
7. Reports outside 200m radius not in same local cluster
8. Expired alerts not shown as active
9. Mock mode when AI credentials missing - demo remains testable

## Phase Implementation

### Phase 1 – Foundation ✅
- React UI (ReportForm, App component)
- FastAPI backend (main.py with all endpoints)
- Database models (SQLAlchemy-ready)
- Basic report APIs

### Phase 2 – AI ✅
- Sarvam STT integration (sarvam_stt.py)
- Gemini intent extraction (gemini_intent.py with mock fallback)
- Telugu and English language support
- Rule-based classification when credentials missing

### Phase 3 – Location ✅
- GPS location capture and storage
- PostGIS nearby search implementation
- 200m radius clustering
- Distance calculation (Haversine formula)

### Phase 4 – Verification ✅
- Independent neighbor confirmations
- Report status transitions (pending → verified)
- Third-party verification workflow

### Phase 5 – Live alerts ⚠️
- WebSocket implementation (websocket.py)
- Real-time dashboard updates
- Notification system (setup required)
- Optional TTS integration

### Phase 6 – Demo readiness ⚠️
- Full workflow testing
- Error handling and edge cases
- Deployment preparation

## Environment Configuration

### .env.example
```
GEMINI_API_KEY=your_gemini_api_key_here
SARVAM_STT_API_KEY=your_sarvam_stt_api_key_here
SARVAM_TTS_API_KEY=your_sarvam_tts_api_key_here
APP_NAME=Line-Bol
ENVIRONMENT=development
DEBUG=True
HOST=0.0.0.0
PORT=8000
DATABASE_URL=postgresql://postgres:password@localhost/line_bol
REDIS_URL=redis://localhost:6379/0
CORS_ORIGINS=["http://localhost:3000", "http://127.0.0.1:3000"]
```

## Development Commands

### Backend
```cmd
cd line-bol\src\api
call venv\Scripts\activate
python -m uvicorn api.main:app --reload --port 8000
deactivate
```

### Frontend
```cmd
cd line-bol\src\frontend
npm install      # Install dependencies (first time only)
npm run dev      # Start development server
npm run build    # Build for production
```

### Testing
```cmd
python test_api.py  # Run all acceptance tests
```

## Deployment

### Production Build

```cmd
cd line-bol\src\frontend
npm install
npm run build    # Creates dist/ folder
```

### Production Backend
```cmd
cd line-bol\src\api
call venv\Scripts\activate
python -m uvicorn api.main:app --port 8000
deactivate
```

### Using Deploy Script
```cmd
line-bol\deploy.bat
```

This script:
1. Creates a virtual environment
2. Installs backend dependencies
3. Installs frontend dependencies
4. Copies .env.example to .env
5. Starts the FastAPI server on port 8000

## Mock Mode

When AI credentials (GEMINI_API_KEY, SARVAM_STT_API_KEY) are not provided, the application automatically falls back to rule-based classification. This ensures:

- Demo remains testable without external API keys
- Clear labeling of mock mode status
- All core workflows functional
- Gradual credential integration possible

## Learn More

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Vite React Documentation](https://vitejs.dev/guide/static-react.html)
- [Sarvam AI Docs](https://sarvam.ai/docs/)
- [Gemini API Docs](https://ai.google.dev/)
- [PostGIS Documentation](https://postgis.net/documentation/)

## MVP Priority
The minimum viable product focuses on making the complete workflow work reliably:
**Telugu voice → AI understanding → nearby report verification → live alert**

Toll-free IVR, outbound calls, Redis, and AWS are added after the core demo is stable.