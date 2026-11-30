# Sarvam STT (Speech-to-Text) integration
# Handles Telugu and English transcription

import requests
from typing import Optional

class SarvamSTT:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.endpoint = "https://api.sarvam.ai/speech-to-text"
    
    def transcribe(self, audio_data: bytes, language: str = "telugu") -> Optional[str]:
        """
        Transcribe audio to text using Sarvam STT.
        Supports Telugu ('te') and English ('en') languages.
        """
        headers = {
            "api-key": self.api_key,
            "Content-Type": "audio/wav"
        }
        
        try:
            response = requests.post(
                self.endpoint,
                headers=headers,
                data=audio_data
            )
            response.raise_for_status()
            result = response.json()
            return result.get("transcript", "")
        except Exception as e:
            print(f"Sarvam STT error: {e}")
            return None
    
    def detect_language(self, audio_data: bytes) -> Optional[str]:
        """Detect the language of the audio input."""
        # Simplified language detection
        # In production, would use Sarvam's language detection endpoint
        return "telugu" if self._is_telugu(audio_data) else "english"
    
    def _is_telugu(self, audio_data: bytes) -> bool:
        """Simple heuristic to detect if audio contains Telugu."""
        # In production, use proper language detection
        return False