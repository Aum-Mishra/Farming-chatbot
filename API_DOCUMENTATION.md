# Multi-Language API Documentation

## Quick Start Examples

### 1. Create Chat Session
```bash
POST /api/chat/new
{
  "crop": null
}

Response:
{
  "session_id": "uuid-here",
  "created_at": "2026-02-22T04:19:02"
}
```

### 2. Send Message with Translation

#### English Query (Baseline)
```bash
POST /api/chat/send
{
  "session_id": "uuid",
  "message": "What is rice farming?",
  "use_voice": false,
  "language": "en"
}

Response:
{
  "response": "Rice farming involves...",
  "audio_url": null,  # No audio requested
  "session_id": "uuid"
}
```

#### Hindi Query (with Translation)
```bash
POST /api/chat/send
{
  "session_id": "uuid",
  "message": "चावल की खेती क्या है?",
  "use_voice": false,
  "language": "hi"
}

Response:
{
  "response": "चावल की खेती चावल उगाने की प्रक्रिया है...",  # Response in Hindi!
  "audio_url": null,
  "session_id": "uuid"
}
```

#### Hindi Query with Audio
```bash
POST /api/chat/send
{
  "session_id": "uuid",
  "message": "धान की खेती कैसे करते हैं?",
  "use_voice": true,  # Enable audio generation
  "language": "hi"
}

Response:
{
  "response": "धान की खेती चावल उगाने की...",  # Hindi response
  "audio_url": "http://localhost:8000/static/audio/response_20260222_041902_hi.mp3",  # Hindi audio!
  "session_id": "uuid"
}
```

### 3. Transcribe Audio in Multiple Languages

#### Hindi Audio Transcription
```bash
POST /api/speech/transcribe?language=hi
[File: audio_hindi.webm]

Response:
{
  "transcript": "धान की खेती क्या है?",  # Transcribed in Hindi
  "language": "hi",
  "confidence": 0.95
}
```

#### Tamil Audio Transcription
```bash
POST /api/speech/transcribe?language=ta
[File: audio_tamil.webm]

Response:
{
  "transcript": "நெல் சாகுபடி...",  # Transcribed in Tamil
  "language": "ta",
  "confidence": 0.92
}
```

## API Endpoints

### Chat Endpoints

#### POST /api/chat/new
Create a new chat session

**Request:**
```json
{
  "crop": "rice" | "wheat" | "corn" | null
}
```

**Response:**
```json
{
  "session_id": "string",
  "created_at": "ISO8601 timestamp"
}
```

---

#### POST /api/chat/send
Send a message and get a response (with optional translation and audio)

**Request:**
```json
{
  "session_id": "string",
  "message": "User query in any language",
  "use_voice": true | false,
  "language": "en" | "hi" | "ta" | "te" | "mr" | "pa" | "gu" | "kn" | "ml"
}
```

**Query Parameters:**
- None (all parameters in body)

**Response:**
```json
{
  "response": "Response text in user's language",
  "audio_url": "http://localhost:8000/static/audio/response_*.mp3" | null,
  "session_id": "string",
  "crop": "detected crop" | null,
  "error": null | "error message"
}
```

**Features:**
- ✅ Automatic translation if language != 'en'
- ✅ Response returns in user's language
- ✅ Audio generated in user's language if use_voice=true
- ✅ Works for all 9 Indian languages + English

---

### Speech Endpoints

#### POST /api/speech/transcribe
Transcribe audio in specified language

**Query Parameters:**
- `language` (optional, default: "en"): Language code for transcription
  - Supported: en, hi, ta, te, mr, pa, gu, kn, ml

**Request:**
```
Form Data:
- file: audio file (WebM, WAV, MP3, etc.)
```

**Response:**
```json
{
  "transcript": "Transcribed text in language",
  "language": "language code",
  "confidence": 0.95,
  "error": null | "error message"
}
```

**Example:**
```bash
curl -X POST "http://localhost:8000/api/speech/transcribe?language=hi" \
  -F "file=@audio.webm"
```

---

### Health Endpoints

#### GET /api/health
Check backend health

**Response:**
```json
{
  "status": "ok"
}
```

---

## Language Codes

| Code | Language | RTL | Script |
|------|----------|-----|--------|
| en | English | No | Latin |
| hi | हिंदी | No | Devanagari |
| ta | தமிழ் | No | Tamil |
| te | తెలుగు | No | Telugu |
| mr | मराठी | No | Devanagari |
| pa | ਪੰਜਾਬੀ | No | Gurmukhi |
| gu | ગુજરાતી | No | Gujarati |
| kn | ಕನ್ನಡ | No | Kannada |
| ml | മലയാളം | No | Malayalam |

## Complete Request/Response Examples

### Example 1: Tamil with Audio

**Request:**
```bash
curl -X POST "http://localhost:8000/api/chat/send" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "550e8400-e29b-41d4-a716-446655440000",
    "message": "நெல் சாகுபடி பற்றி சொல்லு",
    "use_voice": true,
    "language": "ta"
  }'
```

**Response:**
```json
{
  "response": "எந்தப் பயிர் பற்றிக் கேட்கிறீர்கள் என்று சொல்லுங்கள்...",
  "audio_url": "http://localhost:8000/static/audio/response_20260222_041917_ta.mp3",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "crop": null,
  "error": null
}
```

**Note:** Response is in Tamil script (தமிழ்), audio is in Tamil language

---

### Example 2: Telugu without Audio

**Request:**
```bash
curl -X POST "http://localhost:8000/api/chat/send" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "550e8400-e29b-41d4-a716-446655440000",
    "message": "నవ్వు సాగు గురించి సమాచారం",
    "use_voice": false,
    "language": "te"
  }'
```

**Response:**
```json
{
  "response": "మీరు ఏ పంట గురించి అడుగుతున్నారో చెప్పండి...",
  "audio_url": null,
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "crop": null,
  "error": null
}
```

---

### Example 3: Audio Transcription

**Request:**
```bash
curl -X POST "http://localhost:8000/api/speech/transcribe?language=mr" \
  -F "file=@marathi_audio.webm"
```

**Response:**
```json
{
  "transcript": "मराठीतून विचारलेला प्रश्न",
  "language": "mr",
  "confidence": 0.89,
  "error": null
}
```

---

## Error Handling

### Translation Service Errors

If translation fails for any reason:
- The system attempts the request with the original text
- An error message is logged but request continues
- User receives response (possibly in English fallback)

**Example Error Response:**
```json
{
  "response": "Response text (possibly untranslated)",
  "audio_url": null,
  "session_id": "uuid",
  "error": "Translation service temporarily unavailable"
}
```

### Unsupported Language

**Request:**
```json
{
  "language": "xyz"  // Invalid code
}
```

**Response:**
```json
{
  "response": "Error: Unsupported language code: xyz",
  "session_id": "uuid",
  "error": "Unsupported language: xyz"
}
```

### No Session ID

**Response:**
```json
{
  "error": "Session not found"
}
```

---

## Frontend Integration Example

```typescript
import { apiClient } from '@/api/client';

// Select language from dropdown
const selectedLanguage = 'hi';  // User selected Hindi

// Send message
const response = await apiClient.sendMessage(
  sessionId,
  'धान की खेती क्या है?',
  true,  // Use voice
  selectedLanguage  // Pass language
);

// Response will be in Hindi with Hindi audio
console.log(response.response);  // Hindi text
console.log(response.audio_url);  // Hindi audio MP3
```

---

## Performance & Limits

| Operation | Latency | Limit |
|-----------|---------|-------|
| Translation | 1-2s | Per request |
| STT (Whisper) | 2-5s | ~1min audio |
| LLM (Mistral) | 5-30s | ~10000 tokens |
| TTS (gTTS) | 1-3s | ~1000 chars |
| **Total Pipeline** | **10-50s** | Per full request |

---

## Testing

Run comprehensive tests:
```bash
python test_comprehensive.py
```

Expected output:
```
✅ English (Text + Audio): ✓ PASSED
✅ Hindi (Text + Audio): ✓ PASSED
✅ Tamil (Text + Audio): ✓ PASSED
✅ Telugu (Text + Audio): ✓ PASSED
```

---

## Troubleshooting

### Issue: No audio generated
**Solution**: Check `use_voice: true` is set in request

### Issue: Response in English not in target language
**Solution**: Ensure `language` parameter is set correctly and is a supported code

### Issue: Transcription in wrong language
**Solution**: Verify audio language matches `language` query parameter

### Issue: Translation service error
**Solution**: Internet connection required for Google Translate. System falls back to original text if translation fails.

---

## Migration from English-Only API

**Old (English only):**
```json
{
  "session_id": "uuid",
  "message": "What is rice?",
  "use_voice": false
}
```

**New (with language support):**
```json
{
  "session_id": "uuid",
  "message": "What is rice?",
  "use_voice": false,
  "language": "en"  // NEW: Optional, defaults to "en"
}
```

✅ **Backward compatible**: Omitting `language` defaults to "en"
