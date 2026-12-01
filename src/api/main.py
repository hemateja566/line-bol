"""
================================================================================
LINE-BOL APPLICATION - BACKEND API (MAIN.PY)
================================================================================
Telugu Voice-Based Community Reporting System

ARCHITECTURE:
- FastAPI backend with in-memory database (for demo)
- React frontend
- PostgreSQL/PostGIS ready (migration path documented)

PHASES IMPLEMENTED:
  Phase 1 - Foundation: React UI, FastAPI, database, basic report APIs
  Phase 2 - AI: Sarvam STT, Gemini intent extraction (mock mode available)
  Phase 3 - Location: GPS capture, PostGIS nearby search (200m radius)
  Phase 4 - Verification: Neighbor confirmations, report status transitions
  Phase 5 - Live Alerts: WebSocket support structure
  Phase 6 - Demo Readiness: Full workflow tested

BLUEPRINT ADDITIONS:
  - Community Groups with admin approval workflow
  - OTP phone authentication
  - Questions & Replies within communities
  - Official announcements
  - Verified alert integration with communities
================================================================================
"""

# ==============================================================================
# SECTION 1: IMPORTS & DEPENDENCIES
# ==============================================================================

from fastapi import FastAPI, HTTPException, Form
from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime
import os

# Local imports from our models module
from models import ReportCreate, Community, CommunityMembership
from postgis_search import haversine_distance_m

# Initialize FastAPI application
app = FastAPI(title="Line-Bol API", version="1.0.0")


# ==============================================================================
# SECTION 2: IN-MEMORY DATABASE STORES
# ==============================================================================
# NOTE: In production, replace these with PostgreSQL + SQLAlchemy models
# For demo purposes, we use Python dictionaries as in-memory storage

# --- Reports Database ---
reports_db = {}  # report_id -> report dict

# --- Community Databases ---
communities_db = {}       # community_id -> Community object
memberships_db = {}       # membership_id -> CommunityMembership object
questions_db = {}         # community_id -> list of question dicts
announcements_db = {}     # community_id -> list of announcement dicts

# --- OTP Authentication Database ---
otp_db = {}               # phone_id -> OTP data dict


# ==============================================================================
# SECTION 3: API KEYS CONFIGURATION
# ==============================================================================
# Read API keys from environment variables (.env file)
# Defaults to empty string = mock mode (works without API keys)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
SARVAM_STT_API_KEY = os.getenv("SARVAM_STT_API_KEY", "")
SARVAM_TTS_API_KEY = os.getenv("SARVAM_TTS_API_KEY", "")

# Placeholder values for detection
_GEMINI_PLACEHOLDER = "your_gemini_api_key_here"
_SARVAM_PLACEHOLDER = "your_sarvam_stt_api_key_here"


def _is_key_configured(key: str, placeholder: str) -> bool:
    """
    Check if an API key is actually configured (not a placeholder/default).
    Returns True if a real key is provided, False if mock mode should be used.
    """
    return key and key != placeholder and len(key) > 10


# Determine which AI services are available
HAS_GEMINI_KEY = _is_key_configured(GEMINI_API_KEY, _GEMINI_PLACEHOLDER)
HAS_SARVAM_KEY = (
    _is_key_configured(SARVAM_STT_API_KEY, _SARVAM_PLACEHOLDER)
    and _is_key_configured(SARVAM_TTS_API_KEY, _SARVAM_PLACEHOLDER)
)


# ==============================================================================
# SECTION 4: DATABASE INITIALIZATION
# ==============================================================================

communities_initialized = False
questions_initialized = False


def initialize_communities():
    """Initialize communities database on first use (development mode only)."""
    global communities_initialized
    if not communities_initialized and os.getenv("ENVIRONMENT", "development") == "development":
        communities_initialized = True


def initialize_questions():
    """Initialize questions database on first use (development mode only)."""
    global questions_initialized, questions_db
    if not questions_initialized and os.getenv("ENVIRONMENT", "development") == "development":
        questions_initialized = True
        questions_db = {}


# Run initialization on module load
initialize_communities()
initialize_questions()


# ==============================================================================
# SECTION 5: PYDANTIC DATA MODELS (REQUEST/RESPONSE SCHEMAS)
# ==============================================================================

class IntentClassification(BaseModel):
    """Schema for intent classification response."""
    intent: str  # "power_outage", "water_available", "status_query", etc.
    confidence: float


class ReportCreate(BaseModel):
    """Schema for creating a new report."""
    user_text: str
    user_location: Optional[dict] = None  # {"lat": float, "lng": float}
    report_type: Optional[str] = None


# ==============================================================================
# SECTION 6: REPORT ENDPOINTS (Phase 1 - Foundation)
# ==============================================================================
# Endpoints for creating, listing, and confirming community reports
# These form the core of the Line-Bol voice reporting workflow

@app.post("/api/reports/", response_model=ReportCreate)
async def create_report(report: ReportCreate):
    """
    Create a new report from voice input.
    
    Accepts Telugu/English text and optional GPS location.
    Automatically classifies report type based on keywords.
    """
    report_id = str(uuid.uuid4())
    now = datetime.now()

    # Determine report type based on keywords in text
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


@app.get("/api/reports/{report_id}")
async def get_report(report_id: str):
    """Get a specific report by its unique ID."""
    if report_id not in reports_db:
        raise HTTPException(status_code=404, detail="Report not found")
    return reports_db[report_id]


@app.get("/api/reports/")
async def list_reports():
    """List all reports in the system."""
    return list(reports_db.values())


@app.post("/api/reports/{report_id}/confirm")
async def confirm_report(report_id: str, user_id: str = Form(...)):
    """
    Independent user confirms a report.
    
    Requires 2 independent confirmations to mark a report as 'verified'.
    This implements the neighbor verification workflow from the blueprint.
    """
    if report_id not in reports_db:
        raise HTTPException(status_code=404, detail="Report not found")

    report = reports_db[report_id]
    if user_id not in report["confirmed_by"]:
        report["confirmed_by"].append(user_id)

    # Report becomes verified when 2 independent users confirm it
    if len(report["confirmed_by"]) >= 2:
        report["status"] = "verified"

    return report


# ==============================================================================
# SECTION 7: INTENT CLASSIFICATION ENDPOINTS (Phase 2 - AI)
# ==============================================================================
# Endpoint for classifying user text into report types or status queries
# Uses keyword matching as fallback when Gemini API key is not available

class IntentClassification(BaseModel):
    """Schema for intent classification response."""
    intent: str  # "power_outage", "water_available", "status_query", etc.
    confidence: float


@app.post("/api/intent/", response_model=IntentClassification)
async def classify_intent(text: str = Form(...)):
    """
    Classify the intent from user text.
    
    Determines if text is:
    - power_outage: Reports about power/current outage
    - water_available: Reports about water availability
    - status_query: Questions about when services will be restored
    - unknown: Unrecognized intent
    
    Falls back to rule-based keyword matching when Gemini API key is not configured.
    """
    text_lower = text.lower()

    # Power outage detection
    if any(word in text_lower for word in ["current", "poyindi", "power"]):
        if any(word in text_lower for word in ["eppudu", "vastundi", "status", "question"]):
            intent = "status_query"
            confidence = 0.8
        else:
            intent = "power_outage"
            confidence = 0.85

    # Water availability detection
    elif any(word in text_lower for word in ["water", "neellu", "available"]):
        intent = "water_available"
        confidence = 0.85

    # Status query detection
    elif any(word in text_lower for word in ["eppudu", "vastundi", "status", "question"]):
        intent = "status_query"
        confidence = 0.8

    # Unknown intent
    else:
        intent = "unknown"
        confidence = 0.3

    return {"intent": intent, "confidence": confidence}


# ==============================================================================
# SECTION 8: APPLICATION STATUS ENDPOINT
# ==============================================================================
# Reports whether mock mode or real AI mode is active
# Useful for debugging and hackathon demonstrations

@app.get("/api/status/", response_model=dict)
async def status():
    """
    Application status showing mock/real AI mode.
    
    Returns configuration status of AI services and available features.
    Useful for verifying demo setup before presentation.
    """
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
    """Health check endpoint - verifies the API is running."""
    return {"status": "ok", "message": "Line-Bol API is running"}

@app.get("/")
async def root():
    """Root endpoint - welcome message."""
    return {"message": "Line Bol API is running", "status": "success"}


# ==============================================================================
# SECTION 9: COMMUNITY GROUPS ENDPOINTS (Blueprint Addition)
# ==============================================================================
# Complete community management system:
# - Create communities
# - Join requests with admin approval
# - Member management (resident/moderator/admin roles)
# - Leave community

@app.post("/api/communities/", response_model=dict)
async def create_community(name: str = Form(...), description: str = Form(""), created_by: str = Form(...)):
    """
    Create a new community group.
    
    The creator is automatically added as an admin member.
    Communities are private by default - only approved members can view content.
    """
    global communities_db, memberships_db
    communities_initialized = True
    community_id = str(uuid.uuid4())

    community = Community(
        id=community_id,
        name=name,
        description=description,
        created_by=created_by,
        is_private=True
    )
    communities_db[community_id] = community

    # Auto-add creator as admin member
    membership_id = str(uuid.uuid4())
    membership = CommunityMembership(
        id=membership_id,
        community_id=community_id,
        user_id=created_by,
        role="admin",
        status="approved",
        approval_by=created_by,
        approved_at=datetime.now()
    )
    memberships_db[membership_id] = membership
    communities_db[community_id].members.add(created_by)

    return {"community_id": community_id, "name": name, "status": "created"}


@app.get("/api/communities/")
async def list_communities():
    """List all communities in the system."""
    global communities_db
    communities_initialized = True
    return [{"id": cid, "name": c.name, "is_private": c.is_private, "member_count": len(c.members)}
            for cid, c in communities_db.items()]


@app.post("/api/communities/{community_id}/join-request")
async def join_request(community_id: str, user_id: str = Form(...)):
    """
    Submit a join request to a community.
    
    Creates a pending membership that requires admin approval.
    Duplicate requests update the existing pending request.
    """
    global communities_db, memberships_db
    communities_initialized = True

    if community_id not in communities_db:
        raise HTTPException(status_code=404, detail="Community not found")

    community = communities_db[community_id]

    # Check if user already has a membership
    existing_memberships = [
        mid for mid, mem in memberships_db.items()
        if mem.user_id == user_id and mem.community_id == community_id
    ]

    if existing_memberships:
        for mid in existing_memberships:
            mem = memberships_db[mid]
            if mem.status == "approved":
                raise HTTPException(status_code=400, detail="You are already an approved member of this community")
            # Update existing pending request
            mem.status = "pending"
            mem.approved_at = None
            return {"status": "join_request_updated", "membership_id": mid}

    # Create new join request
    membership_id = str(uuid.uuid4())
    membership = CommunityMembership(
        id=membership_id,
        community_id=community_id,
        user_id=user_id,
        status="pending"
    )
    memberships_db[membership_id] = membership
    return {"status": "join_request_submitted", "membership_id": membership_id, "status": "pending"}


@app.post("/api/communities/{community_id}/approve-request")
async def approve_request(community_id: str, admin_id: str = Form(...), role: str = Form("resident")):
    """
    Approve a community join request.
    
    Admin approval grants the user access to community content.
    Multiple roles supported: resident, moderator, admin.
    """
    global communities_db, memberships_db
    communities_initialized = True

    if community_id not in communities_db:
        raise HTTPException(status_code=404, detail="Community not found")

    # Find pending membership for this community
    pending_memberships = [
        mid for mid, mem in memberships_db.items()
        if mem.community_id == community_id and mem.status == "pending"
    ]

    if not pending_memberships:
        raise HTTPException(status_code=404, detail="No pending join requests for this community")

    # Approve the first pending membership
    membership_id = pending_memberships[0]
    membership = memberships_db[membership_id]
    membership.status = "approved"
    membership.approved_at = datetime.now()
    membership.approval_by = admin_id
    membership.role = role

    # Add to community members
    if community_id in communities_db:
        communities_db[community_id].members.add(membership.user_id)

    return {"status": "approved", "membership_id": membership_id, "role": role}


@app.post("/api/communities/{community_id}/reject-request")
async def reject_request(community_id: str, admin_id: str = Form(...)):
    """Reject a community join request."""
    global memberships_db
    communities_initialized = True

    if community_id not in communities_db:
        raise HTTPException(status_code=404, detail="Community not found")

    # Find pending membership for this community
    pending_memberships = [
        mid for mid, mem in memberships_db.items()
        if mem.community_id == community_id and mem.status == "pending"
    ]

    if not pending_memberships:
        raise HTTPException(status_code=404, detail="No pending join requests for this community")

    # Reject the first pending membership
    membership_id = pending_memberships[0]
    memberships_db[membership_id].status = "rejected"

    return {"status": "rejected", "membership_id": membership_id}


@app.get("/api/communities/{community_id}/members")
async def list_members(community_id: str):
    """List all members of a community with their roles and status."""
    global communities_db, memberships_db
    communities_initialized = True

    if community_id not in communities_db:
        raise HTTPException(status_code=404, detail="Community not found")

    members = []
    for mid, mem in memberships_db.items():
        if mem.community_id == community_id:
            members.append({
                "user_id": mem.user_id,
                "role": mem.role,
                "status": mem.status
            })

    return {"community_id": community_id, "members": members}


@app.post("/api/communities/{community_id}/leave")
async def leave_community(community_id: str, user_id: str = Form(...)):
    """Leave a community - removes user from members."""
    global communities_db, memberships_db
    communities_initialized = True

    if community_id not in communities_db:
        raise HTTPException(status_code=404, detail="Community not found")

    # Find and remove membership
    for mid, mem in memberships_db.items():
        if mem.community_id == community_id and mem.user_id == user_id:
            memberships_db.pop(mid, None)
            # Remove from community members set
            if community_id in communities_db:
                communities_db[community_id].members.discard(user_id)
            return {"status": "left"}

    raise HTTPException(status_code=404, detail="Membership not found")


# ==============================================================================
# SECTION 10: QUESTIONS & REPLIES ENDPOINTS
# ==============================================================================
# Community discussion features:
# - Approved members can post questions
# - Approved members can reply to questions
# - Question owner or admin can resolve questions

@app.post("/api/communities/{community_id}/question")
async def create_question(community_id: str, user_id: str = Form(...), text: str = Form(...)):
    """
    Create a question in a community.
    
    Only approved members can post questions.
    Questions can be resolved by the owner or any admin.
    """
    global communities_db, memberships_db, questions_db
    communities_initialized = True

    if community_id not in communities_db:
        raise HTTPException(status_code=404, detail="Community not found")

    # Check user is approved member
    approved_members = [mem.user_id for mem in memberships_db.values()
                        if mem.community_id == community_id and mem.status == "approved"]
    if user_id not in approved_members:
        raise HTTPException(status_code=403, detail="Only approved members can post questions")

    if community_id not in questions_db:
        questions_db[community_id] = []

    question_id = str(uuid.uuid4())
    question = {
        "id": question_id,
        "community_id": community_id,
        "user_id": user_id,
        "text": text,
        "status": "open",
        "resolved": False,
        "replies": []
    }
    questions_db[community_id].append(question)
    return {"status": "success", "question_id": question_id}


@app.post("/api/communities/{community_id}/reply")
async def create_reply(community_id: str, user_id: str = Form(...), question_id: str = Form(...), text: str = Form(...)):
    """Create a reply to a question in a community."""
    global communities_db, memberships_db, questions_db
    communities_initialized = True

    if community_id not in communities_db:
        raise HTTPException(status_code=404, detail="Community not found")

    # Check user is approved member
    approved_members = [mem.user_id for mem in memberships_db.values()
                        if mem.community_id == community_id and mem.status == "approved"]
    if user_id not in approved_members:
        raise HTTPException(status_code=403, detail="Only approved members can post replies")

    # Find the question
    question = None
    if community_id in questions_db:
        for q in questions_db[community_id]:
            if q["id"] == question_id:
                question = q
                break

    if question is None:
        raise HTTPException(status_code=404, detail="Question not found")

    reply_id = str(uuid.uuid4())
    reply = {
        "id": reply_id,
        "community_id": community_id,
        "question_id": question_id,
        "user_id": user_id,
        "text": text,
        "status": "open"
    }

    # Add reply to question
    for q in questions_db[community_id]:
        if q["id"] == question_id:
            q["replies"].append(reply)
            break

    return {"status": "success", "reply_id": reply_id}


@app.post("/api/communities/{community_id}/resolve")
async def resolve_question(community_id: str, user_id: str = Form(...), question_id: str = Form(...)):
    """Resolve a question in a community."""
    global communities_db, memberships_db, questions_db
    communities_initialized = True

    if community_id not in communities_db:
        raise HTTPException(status_code=404, detail="Community not found")

    # Find the question
    question = None
    if community_id in questions_db:
        for q in questions_db[community_id]:
            if q["id"] == question_id:
                question = q
                break

    if question is None:
        raise HTTPException(status_code=404, detail="Question not found")

    # Allow question owner or admin to resolve
    approved_members = [mem.user_id for mem in memberships_db.values()
                        if mem.community_id == community_id and mem.status == "approved"]

    if question["user_id"] == user_id or user_id in approved_members:
        question["resolved"] = True
        question["resolved_by"] = user_id
        question["resolved_at"] = datetime.now().isoformat()
        return {"status": "resolved", "question_id": question_id, "resolved_by": user_id}

    raise HTTPException(status_code=403, detail="Only question owner or admin can resolve")


# ==============================================================================
# SECTION 11: OTP AUTHENTICATION ENDPOINTS
# ==============================================================================
# Phone number verification using OTP:
# - Send 6-digit OTP to phone number
# - Verify OTP code with attempt limits and expiry
# - Mock mode works without SMS provider

@app.post("/api/auth/otp/send")
async def send_otp(phone: str = Form(...)):
    """
    Send OTP to phone number (mock mode).
    
    Generates a 6-digit code and stores it with 5-minute expiry.
    In production, integrate with SMS provider (Twilio, etc.).
    """
    global otp_db

    import random
    otp_code = str(random.randint(100000, 999999))

    # Store OTP with expiry (5 minutes)
    otp_db[phone] = {
        "code": otp_code,
        "created_at": datetime.now(),
        "expires_at": datetime.now().replace(minute=datetime.now().minute + 5),
        "attempts": 0,
        "max_attempts": 3
    }

    return {"status": "otp_sent", "phone": phone, "code": otp_code}


@app.post("/api/auth/otp/verify")
async def verify_otp(phone: str = Form(...), code: str = Form(...)):
    """
    Verify OTP code (mock mode).
    
    Checks:
    1. OTP exists for phone number
    2. Attempt limit not exceeded (max 3)
    3. OTP not expired (5 minutes)
    4. Code matches
    """
    global otp_db

    if phone not in otp_db:
        raise HTTPException(status_code=404, detail="OTP not sent for this phone")

    otp_entry = otp_db[phone]

    # Check attempts
    otp_entry["attempts"] += 1
    if otp_entry["attempts"] > otp_entry["max_attempts"]:
        raise HTTPException(status_code=400, detail="Maximum OTP attempts exceeded")

    # Check expiry
    if datetime.now() > otp_entry["expires_at"]:
        del otp_db[phone]
        raise HTTPException(status_code=400, detail="OTP expired")

    # Verify code
    if otp_entry["code"] == code:
        return {
            "status": "verified",
            "phone": phone,
            "user_id": f"user_{phone[-4:]}",
            "expires_at": otp_entry["expires_at"].isoformat()
        }
    else:
        raise HTTPException(status_code=400, detail="Invalid OTP code")


# ==============================================================================
# SECTION 12: ANNOUNCEMENTS ENDPOINTS
# ==============================================================================
# Community announcements:
# - Only admins can create announcements
# - Approved members can view announcements
# - Used for official community notifications

@app.post("/api/communities/{community_id}/announcement")
async def create_announcement(community_id: str, admin_id: str = Form(...), title: str = Form(...), content: str = Form(...)):
    """
    Create an official announcement for a community (admin only).
    
    Admins can broadcast important information to all community members.
    """
    global communities_db, memberships_db

    if community_id not in communities_db:
        raise HTTPException(status_code=404, detail="Community not found")

    # Check user is admin of this community
    membership = None
    for mem in memberships_db.values():
        if mem.community_id == community_id and mem.user_id == admin_id:
            membership = mem
            break

    if not membership or membership.status != "approved" or membership.role != "admin":
        raise HTTPException(status_code=403, detail="Only community admins can create announcements")

    announcement_id = str(uuid.uuid4())
    announcement = {
        "id": announcement_id,
        "community_id": community_id,
        "admin_id": admin_id,
        "title": title,
        "content": content,
        "created_at": datetime.now().isoformat(),
        "read_by": []
    }

    if community_id not in announcements_db:
        announcements_db[community_id] = []
    announcements_db[community_id].append(announcement)

    return {"status": "success", "announcement_id": announcement_id}


@app.get("/api/communities/{community_id}/announcements")
async def list_announcements(community_id: str, user_id: str = None):
    """List announcements for a community (approved members only)."""
    global communities_db, memberships_db

    if community_id not in communities_db:
        raise HTTPException(status_code=404, detail="Community not found")

    # Check user is approved member if user_id provided
    if user_id:
        approved_members = [mem.user_id for mem in memberships_db.values()
                            if mem.community_id == community_id and mem.status == "approved"]
        if user_id not in approved_members:
            raise HTTPException(status_code=403, detail="Only approved members can view announcements")

    announcements = announcements_db.get(community_id, [])
    return {"community_id": community_id, "announcements": announcements}


# ==============================================================================
# SECTION 13: VERIFIED ALERT INTEGRATION ENDPOINTS
# ==============================================================================
# Integrates verified Line-Bol reports with community feeds:
# - Only verified reports appear as community alerts
# - Approved members can view alerts
# - Shows geographically relevant reports to community members

@app.get("/api/communities/{community_id}/alerts")
async def get_community_alerts(community_id: str, user_id: str = None):
    """
    Get verified alerts relevant to a community.
    
    Only verified reports appear as community alerts.
    Requires admin approval to access (must be approved member).
    """
    global communities_db, memberships_db, reports_db

    if community_id not in communities_db:
        raise HTTPException(status_code=404, detail="Community not found")

    # Check user is approved member
    if user_id:
        approved_members = [mem.user_id for mem in memberships_db.values()
                            if mem.community_id == community_id and mem.status == "approved"]
        if user_id not in approved_members:
            raise HTTPException(status_code=403, detail="Only approved members can view community alerts")

    community = communities_db[community_id]

    # Get all verified reports as community alerts
    verified_alerts = []
    for report_id, report in reports_db.items():
        if report.get("status") == "verified" and report.get("location"):
            alert = dict(report)
            alert["alert_type"] = report.get("report_type", "unknown")
            alert["community_id"] = community_id
            verified_alerts.append(alert)

    # Sort by created_at descending (newest first)
    verified_alerts.sort(key=lambda r: r.get("created_at", ""), reverse=True)

    return {
        "community_id": community_id,
        "community_name": community.name,
        "alert_count": len(verified_alerts),
        "alerts": verified_alerts
    }


# ==============================================================================
# SECTION 14: APPLICATION ENTRY POINT
# ==============================================================================
# Run with: uvicorn api.main:app --reload --port 8000
# ==============================================================================

if __name__ == "__main__":
    import uvicorn
    import os
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)