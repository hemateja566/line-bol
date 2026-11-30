# Database models for Line-Bol application
# In production, these would map to SQLAlchemy models or PORM models

from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional, List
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