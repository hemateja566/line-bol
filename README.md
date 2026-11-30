# Line-Bol Application

A Telugu voice-based community reporting system for local issues (power outages, water availability, etc.).

## Quick Start (Windows Command Prompt)

Follow these steps to get the application running:

```cmd
mkdir line-bol
cd line-bol
opencode
```

## Phase Implementation Plan

The application is built in 6 phases as described in the blueprint:

### Phase 1 – Foundation
- Create React UI
- FastAPI app
- Database connection
- Basic report APIs

### Phase 2 – AI
- Integrate Sarvam transcription
- Gemini intent extraction
- Test Telugu and English

### Phase 3 – Location
- Capture GPS
- Enable PostGIS
- Implement 200m/30-minute matching

### Phase 4 – Verification
- Independent neighbor confirmations
- Report status transitions

### Phase 5 – Live alerts
- WebSockets
- Dashboard updates
- Notifications
- Optional TTS

### Phase 6 – Demo readiness
- Test full workflow
- Fix errors
- Deploy and prepare short demo

## MVP Priority

The minimum viable product focuses on making the complete workflow work reliably:
**Telugu voice → AI understanding → nearby report verification → live alert**

Toll-free IVR, outbound calls, Redis, and AWS are added after the core demo is stable.

## Project Structure

```
line-bol/
├── src/
│   ├── api/           # FastAPI backend endpoints
│   │   ├── main.py    # Main application entry point
│   │   ├── models.py  # Database models
│   │   ├── intent.py  # Intent classification
│   │   ├── sarvam_stt.py  # Sarvam Speech-to-Text
│   │   ├── gemini_intent.py  # Gemini intent extraction
│   │   ├── postgis_search.py  # Nearby search (200m radius)
│   │   ├── websocket.py  # Live alerts
│   │   └── sarvam_tts.py  # Sarvam Text-to-Speech
│   ├── frontend/      # React UI components
│   └── models/        # Data models
├── .env.example      # Environment variables template
├── README.md         # This file
└── package.json      # Frontend dependencies (to be created)
```

## Development Commands

### Backend (FastAPI)
```cmd
cd line-bol
cd src
python -m uvicorn api.main:app --reload --port 8000
```

### Frontend (React)
```cmd
# Install dependencies
npm install

# Start development server
npm run dev
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/reports/` | POST | Create a new report from voice input |
| `/api/reports/{id}` | GET | Get report by ID |
| `/api/reports/` | GET | List all reports |
| `/api/reports/{id}/confirm` | POST | Confirm a report (independent user) |
| `/api/intent/` | POST | Classify intent from text |
| `/api/health/` | GET | Health check |

## Acceptance Tests (from Blueprint)

The following test cases should pass:

1. "Current poyindi" is classified as a power-outage report.
2. "Neellu vachayi" is classified as water available.
3. "Maa street lo current ledu" creates a report with the user's GPS location.
4. "Current eppudu vastundi?" is a status query, not a report.
5. One report remains pending until two other independent users confirm it.
6. A third resident's confirmation verifies the report and updates connected dashboards.
7. Reports outside the 200m radius are not included in the same local cluster.
8. Expired alerts are no longer shown as active.
9. If AI credentials are missing, mock mode is clearly labelled and the rest of the demo remains testable.

## Learn More

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Sarvam AI Docs](https://sarvam.ai/docs/)
- [Gemini API Docs](https://ai.google.dev/)
- [PostGIS Documentation](https://postgis.net/documentation/)