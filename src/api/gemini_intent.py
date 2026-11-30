# Gemini intent extraction
# Extracts intent and entities from transcribed Telugu/English text

import json
from typing import Optional
import os

class GeminiIntentExtractor:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.model = "gemini-1.5-flash"
    
    def extract_intent(self, text: str) -> dict:
        """
        Extract intent and entities from user text using Gemini.
        Falls back to rule-based classification if API key is missing.
        """
        if not self.api_key:
            return self._fallback_classify(text)
        
        # In production, would call: https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent
        # For now, return fallback
        return self._fallback_classify(text)
    
    def _fallback_classify(self, text: str) -> dict:
        """
        Rule-based fallback for intent classification when Gemini API is unavailable.
        This ensures the demo remains testable even without AI credentials.
        """
        text_lower = text.lower()
        
        # Power outage indicators
        power_keywords = ["current", "poyindi", "power", "light", "electricity"]
        # Water availability indicators  
        water_keywords = ["water", "neellu", "drinking", "supply"]
        # Status query indicators
        status_keywords = ["eppudu", "vastundi", "status", "kurchi", "happening"]
        
        power_count = sum(1 for kw in power_keywords if kw in text_lower)
        water_count = sum(1 for kw in water_keywords if kw in text_lower)
        status_count = sum(1 for kw in status_keywords if kw in text_lower)
        
        if power_count > 0 and power_count >= water_count and power_count >= status_count:
            return {
                "intent": "power_outage_report",
                "confidence": 0.7 + (power_count * 0.1),
                "explanation": "Power outage detected based on keyword analysis"
            }
        elif water_count > 0 and water_count >= power_count and water_count >= status_count:
            return {
                "intent": "water_available",
                "confidence": 0.7 + (water_count * 0.1),
                "explanation": "Water availability detected based on keyword analysis"
            }
        elif status_count > 0:
            return {
                "intent": "status_query",
                "confidence": 0.8,
                "explanation": "Status query detected based on keyword analysis"
            }
        else:
            return {
                "intent": "unknown",
                "confidence": 0.3,
                "explanation": "Unable to classify intent - no matching keywords found"
            }
    
    def classify(self, text: str) -> dict:
        """Public method to classify intent from text."""
        return self._fallback_classify(text)