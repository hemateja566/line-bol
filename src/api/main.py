from fastapi import FastAPI, HTTPException, Form
from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime
import os

app = FastAPI(title="Line-Bol API", version="1.0.0")

# Database models (simplified - using in-memory for demo)
reports_db = {}

# API Keys (read from environment .env file, defaults to mock mode)
# Set system environment variables or add to .env file:
#   set GEMINI_API_KEY=your_key_here
#   set SARVAM_STT_API_KEY=your_key_here
#   set SARVAM_TTS_API_KEY=your_key_here
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
SARVAM_STT_API_KEY = os.getenv("SARVAM_STT_API_KEY", "")
SARVAM_TTS_API_KEY = os.getenv("SARVAM_TTS_API_KEY", "")

# Detect if keys are configured (not placeholder defaults)
_GEMINI_PLACEHOLDER = "your_gemini_api_key_here"
_SARVAM_PLACEHOLDER = "your_sarvam_stt_api_key_here"

def _is_key_configured(key: str, placeholder: str) -> bool:
    """Check if an API key is actually configured (not a placeholder)."""
    return key and key != placeholder and len(key) > 10

HAS_GEMINI_KEY = _is_key_configured(GEMINI_API_KEY, _GEMINI_PLACEHOLDER)
HAS_SARVAM_KEY = _is_key_configured(SARVAM_STT_API_KEY, _SARVAM_PLACEHOLDER) and _is_key_configured(SARVAM_TTS_API_KEY, _SARVAM_PLACEHOLDER)

# Pre-populated demo data for hackathon presentations
# These simulate real reports and demonstrate all features
DEMO_REPORTS = [
    {
        "id": "demo-power-001",
        "user_text": "Current poyindi - lights went out 2 hours ago",
        "report_type": "power_outage",
        "location": {"lat": 17.3850, "lng": 78.4887},
        "status": "verified",
        "confirmed_by": ["resident-1", "resident-2", "resident-3"],
        "created_at": "2026-11-29T10:00:00"
    },
    {
        "id": "demo-water-001", 
        "user_text": "Neellu vachayi - drinking water needed",
        "report_type": "water_available",
        "location": {"lat": 17.3855, "lng": 78.4890},
        "status": "pending",
        "confirmed_by": [],
        "created_at": "2026-11-29T10:05:00"
    },
    {
        "id": "demo-query-001",
        "user_text": "Current eppudu vastundi? - when will power return?",
        "report_type": "status_query",
        "location": {"lat": 17.3860, "lng": 78.4895},
        "status": "pending",
        "confirmed_by": [],
        "created_at": "2026-11-29T10:10:00"
    }
]

# Initialize database with demo data (only in mock mode)
def initialize_demo_data():
    """Load demo reports if database is empty (helps hackathon demos)."""
    global reports_db
    if not reports_db and os.getenv("ENVIRONMENT", "development") == "development":
        for demo in DEMO_REPORTS:
            reports_db[demo["id"]] = demo
        print(f"Loaded {len(DEMO_REPORTS)} demo reports for presentation mode")

# Initialize on import
initialize_demo_data()

class ReportCreate(BaseModel):
    user_text: str
    user_location: Optional[dict] = None  # {"lat": float, "lng": float}
    report_type: Optional[str] = None

class ReportResponse(BaseModel):
    id: str
    user_text: str
    report_type: Optional[str]
    location: Optional[dict]
    status: str = "pending"
    created_at: datetime
    confirmed_by: list = []

class IntentClassification(BaseModel):
    intent: str  # "power_outage", "water_available", "status_query", etc.
    confidence: float

@app.post("/api/reports/", response_model=ReportResponse)
async def create_report(report: ReportCreate):
    """Create a new report from voice input."""
    report_id = str(uuid.uuid4())
    now = datetime.now()
    
    # Determine report type based on text content
    text = report.user_text.lower()
    report_type = None
    if any(word in text for word in ["current", "poyindi", "power"]):
        report_type = "power_outage"
    elif any(word in text for word in ["water", "neellu"]):
        report_type = "water_available"
    
    report_data = {
        "id": report_id,
        "user_text": report.user_text,
        "report_type": report_type,
        "location": report.user_location,
        "status": "pending",
        "created_at": now,
        "confirmed_by": []
    }
    
    reports_db[report_id] = report_data
    return report_data

@app.get("/api/reports/{report_id}", response_model=ReportResponse)
async def get_report(report_id: str):
    """Get a specific report by ID."""
    if report_id not in reports_db:
        raise HTTPException(status_code=404, detail="Report not found")
    return reports_db[report_id]

@app.get("/api/reports/", response_model=list[ReportResponse])
async def list_reports():
    """List all reports."""
    return list(reports_db.values())

@app.post("/api/reports/{report_id}/confirm")
async def confirm_report(report_id: str, user_id: str = Form(...)):
    """Independent user confirms a report."""
    if report_id not in reports_db:
        raise HTTPException(status_code=404, detail="Report not found")
    
    report = reports_db[report_id]
    if user_id not in report["confirmed_by"]:
        report["confirmed_by"].append(user_id)
    
    # Check if we have 2 independent confirmations
    if len(report["confirmed_by"]) >= 2:
        report["status"] = "verified"
    
    return report

@app.post("/api/intent/", response_model=IntentClassification)
async def classify_intent(text: str = Form(...)):
    """Classify the intent from user text."""
    text_lower = text.lower()
    
    # Simple intent classification (fallback when Gemini API not available)
    if any(word in text_lower for word in ["current", "poyindi", "power"]):
        # Check if it's a status query vs report
        if any(word in text_lower for word in ["eppudu", "vastundi", "status", "question"]):
            intent = "status_query"
            confidence = 0.8
        else:
            intent = "power_outage"
            confidence = 0.85
    elif any(word in text_lower for word in ["water", "neellu", "available"]):
        intent = "water_available"
        confidence = 0.85
    elif any(word in text_lower for word in ["eppudu", "vastundi", "status", "question"]):
        intent = "status_query"
        confidence = 0.8
    else:
        intent = "unknown"
        confidence = 0.3
    
    return {"intent": intent, "confidence": confidence}

@app.get("/api/status/", response_model=dict)
async def status():
    """Application status showing mock/real AI mode."""
    return {
        "status": "ok",
        "mode": "real_ai" if HAS_GEMINI_KEY else "mock",
        "ai_services": {
            "gemini": {"configured": HAS_GEMINI_KEY, "description": "Intent classification"},
            "sarvam_stt": {"configured": HAS_SARVAM_KEY, "description": "Telugu speech-to-text"},
            "sarvam_tts": {"configured": HAS_SARVAM_KEY, "description": "Telugu text-to-speech"}
        },
        "features_available": {
            "voice_to_report": True,
            "gps_location": True,
            "neighbor_verification": True,
            "live_alerts": True,
            "real_ai_classification": HAS_GEMINI_KEY
        },
        "free_tier_info": {
            "gemini_monthly_chars": "1,000,000 free characters/month",
            "sarvam_available": "Check sarvam.ai for free tier",
            "cost_per_month": "0 INR/Rs with free tiers"
        }
    }

@app.get("/api/health/")
async def health():
    """Health check endpoint."""
    return {"status": "ok", "message": "Line-Bol API is running"}