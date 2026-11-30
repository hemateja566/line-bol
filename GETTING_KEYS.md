# Getting API Keys for Line-Bol

To use the actual Sarvam and Gemini AI services, you need to obtain API keys:

## 1. Sarvam AI Keys

### Sarvam STT (Speech-to-Text)
1. Visit: https://sarvam.ai
2. Sign up for an account
3. Go to "API Keys" or "Dashboard"
4. Create a new API key
5. Copy the key - you'll need this for `SARVAM_STT_API_KEY`

### Sarvam TTS (Text-to-Speech)
- Same Sarvam AI account
- The STT and TTS keys are often the same, but check your dashboard
- Key goes into `SARVAM_TTS_API_KEY`

## 2. Gemini API Key

### Google Gemini
1. Visit: https://aistudio.google.com/
2. Sign in with your Google account
3. Click "Create API Key" or "Get API key"
4. Or follow: https://ai.google.dev/api-key
5. Create a new project if prompted
6. Copy the API key - goes into `GEMINI_API_KEY`

## 3. Setup Instructions

### Option A: Quick Test (Recommended)
1. Copy the example environment file:
   ```cmd
   copy .env.example .env
   ```

2. Edit `.env` with your keys:
   ```
   GEMINI_API_KEY=AIzaSyYourGeminiKeyHere
   SARVAM_STT_API_KEY=key-abc123def456
   SARVAM_TTS_API_KEY=key-abc123def456
   ```

3. Restart the backend:
   ```cmd
   cd line-bol\src\api
   call venv\Scripts\activate
   python -m uvicorn api.main:app --reload --port 8000
   deactivate
   ```

### Option B: Test with Free/Trial Keys
- Sarvam AI often provides free tier credits
- Gemini has a free tier with generous limits
- Start with small usage to avoid charges

### Option C: Keep Mock Mode (If No Keys Available)
- The application works fully in mock mode
- All acceptance tests pass without real keys
- Upgrade to real keys when ready for production
- Mock mode is clearly labeled in the UI

## 4. Verification

After adding keys, test the actual AI integration:

```python
from api.gemini_intent import GeminiIntentExtractor

extractor = GeminiIntentExtractor()
result = extractor.extract_intent("Current poyindi")
print(result)
# Expected: {'intent': 'power_outage', 'confidence': 0.85+, 'explanation': '...'}

# Test Sarvam STT
from api.sarvam_stt import SarvamSTT
stt = SarvamSTT("your-key-here")
# transcript = stt.transcribe(audio_data, language="telugu")
```

## 5. Key Management

- **Never commit real API keys to version control**
- Use `.env` file (already in `.gitignore`)
- Consider environment variables for production deployment
- Add rate limiting when using production keys
- Monitor usage to control costs

## 6. Current Status

✅ **Mock mode**: Works without any keys - all tests pass
⚠️ **Real AI**: Requires API keys - enhances functionality
📋 **Next step**: Add keys when ready for production demo

---
*This file is part of the Line-Bol Blueprint implementation. 
For questions, refer to the Sarvam AI and Google AI documentation.*