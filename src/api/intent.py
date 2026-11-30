# Intent classification for user voice inputs
# Integrates with Gemini for natural language understanding

from typing import Optional, Literal

IntentType = Literal["power_outage", "water_available", "status_query", "unknown"]

class IntentResult:
    def __init__(self, intent: IntentType, confidence: float, explanation: str = ""):
        self.intent = intent
        self.confidence = confidence
        self.explanation = explanation
    
    def to_dict(self) -> dict:
        return {
            "intent": self.intent,
            "confidence": self.confidence,
            "explanation": self.explanation
        }
    
    @classmethod
    def from_gemini(cls, gemini_response: dict) -> "IntentResult":
        """Create IntentResult from Gemini API response."""
        intent_map = {
            "power_outage": "power_outage",
            "water_available": "water_available", 
            "status_query": "status_query"
        }
        intent = intent_map.get(
            gemini_response.get("intent", "").lower(),
            "unknown"
        )
        confidence = gemini_response.get("confidence", 0.5)
        return cls(
            intent=intent,
            confidence=confidence,
            explanation=gemini_response.get("explanation", "")
        )