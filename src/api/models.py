# Database models for Line-Bol application
# In production, these would map to SQLAlchemy models or PORM models

from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional, List, Set
import uuid

@dataclass
class Report:
    id: str
    user_text: str
    report_type: Optional[str] = None
    location: Optional[dict] = None  # {"lat": float, "lng": float}
    status: str = "pending"  # pending, verified, resolved
    created_at: datetime = None
    confirmed_by: List[str] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.confirmed_by is None:
            self.confirmed_by = []

@dataclass
class User:
    id: str
    name: str
    location: Optional[dict] = None
    is_active: bool = True

@dataclass 
class GPSLocation:
    lat: float
    lng: float
    accuracy_meters: Optional[float] = None
    
    def to_dict(self) -> dict:
        return {"lat": self.lat, "lng": self.lng}
    
    @classmethod
    def from_dict(cls, data: dict) -> "GPSLocation":
        return cls(
            lat=data.get("lat", 0.0),
            lng=data.get("lng", 0.0),
            accuracy_meters=data.get("accuracy_meters")
        )

# Report creation model
@dataclass
class ReportCreate:
    user_text: str
    user_location: Optional[dict] = None  # {"lat": float, "lng": float}
    report_type: Optional[str] = None

# Community Models
@dataclass
class Community:
    id: str
    name: str
    description: str = ""
    created_by: str = ""  # user_id
    is_private: bool = True  # Only approved members can view content
    created_at: datetime = None
    members: Set[str] = None  # Set of user_ids
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.members is None:
            self.members = set()

@dataclass
class CommunityMembership:
    id: str
    community_id: str
    user_id: str
    role: str = "resident"  # resident, moderator, admin
    status: str = "pending"  # pending, approved, rejected
    joined_at: datetime = None
    approved_at: datetime = None
    approval_by: str = ""  # admin user_id who approved
    
    def __post_init__(self):
        if self.joined_at is None:
            self.joined_at = datetime.now()
        if self.approved_at is None:
            self.approved_at = datetime.now()