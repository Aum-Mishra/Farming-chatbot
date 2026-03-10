# Audio Feature Implementation - Complete Documentation

## Overview
The audio feature has been fully implemented to enable farmers to:
1. **Record audio queries** using the microphone button
2. **Automatically transcribe** audio to text (Speech-to-Text)
3. **Process text** through the chatbot LLM logic  
4. **Generate audio responses** (Text-to-Speech)
5. **Play responses** through the audio player

---

## Architecture Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    FARMER'S VOICE QUERY                         │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│          1. FRONTEND: Audio Recording (VoiceControls.tsx)      │
│   - Click microphone button → starts recording                 │
│   - MediaRecorder API records WebM audio blob                 │
│   - Click stop button → stops recording                        │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│     2. FRONTEND: Send to Backend (/api/speech/transcribe)       │
│   - Converts audio blob to File                                │
│   - Sends as FormData to STT endpoint                          │
│   - Shows "Processing..." spinner                             │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  3. BACKEND: Speech Recognition (stt_service.transcribe_audio) │
│   - Receives audio file from FormData                          │
│   - Extracts text using speech_recognition library            │
│   - Returns {"text": "farmer's question", "status": "success"} │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│    4. FRONTEND: Auto-Submit Message (ChatArea.handleTranscribed)│
│   - Receives transcribed text from onTranscribed callback      │
│   - Sets isVoiceMode = true (signals this is a voice message) │
│   - Calls onSendMessage(text, undefined, true)                │
│     └─ useVoice: true ◄── CRITICAL FLAG                       │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 5. FRONTEND: Send to Chat Endpoint (App.handleSendMessage)    │
│   - Calls apiClient.sendMessage(sessionId, text, useVoice:true)│
│   - Sends to /api/chat/send with use_voice parameter          │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│     6. BACKEND: Process Query (main.py:/api/chat/send)         │
│   - Receives message with session_id, message, use_voice:true │
│   - Calls chat_service.chat() to generate response            │
│   - Returns LLM-generated response text                        │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 7. BACKEND: TTS Generation (tts_service.text_to_speech)        │
│   - Checks: if request.use_voice == true                      │
│   - Calls gTTS library to convert response text to MP3         │
│   - Saves audio file to /static/audio/ directory              │
│   - Returns audio_url: "/static/audio/response_xxxxx.mp3"     │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  8. FRONTEND: Display Response with Audio (ChatArea.tsx)       │
│   - Receives response with audio_url property                 │
│   - Displays text message with audio player button            │
│   - VoiceControls shows play button with Volume2 icon        │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│   9. FARMER: Play Audio Response                              │
│   - Clicks Volume2 button on response                         │
│   - Audio player plays response MP3                           │
│   - Farmer hears chatbot's answer!                            │
└─────────────────────────────────────────────────────────────────┘
```

---

## Key Code Changes

### 1. **VoiceControls.tsx** - Audio Recording
```tsx
// Records audio and sends to STT endpoint
mediaRecorder.onstop = async () => {
  const blob = new Blob(chunksRef.current, { type: 'audio/webm' });
  const file = new File([blob], 'recording.webm', { type: 'audio/webm' });

  setIsProcessing(true);
  try {
    const result = await apiClient.transcribeAudio(file);
    if (result?.text) {
      onTranscribed?.(result.text);  // Pass text to ChatArea
    }
  } catch (err) {
    console.error('Transcription failed:', err);
  } finally {
    setIsProcessing(false);
  }
};
```

### 2. **ChatArea.tsx** - Auto-Submit Voice Messages
```tsx
// Properly handles transcribed text and sends with use_voice flag
const handleTranscribed = (text: string) => {
  setMessageInput(text);
  setIsVoiceMode(true);
  // Auto-send after transcription completes with use_voice flag
  setTimeout(() => {
    onSendMessage(text, undefined, true);  // ◄── use_voice: true
    setMessageInput('');
    setIsVoiceMode(false);
  }, 100);
};
```

### 3. **App.tsx** - Pass useVoice Flag
```tsx
const handleSendMessage = async (content: string, imageFile?: File, useVoice?: boolean) => {
  // ... message handling ...
  
  // Regular text message (including voice-transcribed messages)
  const result = await apiClient.sendMessage(activeChatId, content, useVoice === true);
  //                                                                    ◄── Passes flag
```

### 4. **client.ts** - API Client
```tsx
async sendMessage(sessionId: string, message: string, useVoice: boolean = false) {
  // ...
  body: JSON.stringify({
    session_id: sessionId,
    message,
    use_voice: useVoice,  // ◄── CRITICAL: Signals backend to generate TTS
  }),
  // ...
}
```

### 5. **Backend main.py** - TTS Integration
```python
@app.post("/api/chat/send")
async def send_message(request: MessageRequest):
  # Process message
  result = chat_service.chat(request.session_id, request.message)
  
  # Generate TTS if requested
  if request.use_voice:  # ◄── Check use_voice flag
    tts_result = tts_service.text_to_speech(result["response"])
    if not tts_result.get("error"):
      result["audio_url"] = tts_result["audio_url"]  # ◄── Return audio URL
  
  return result
```

---

## Testing Instructions

### Full Audio Loop Test

**Prerequisites:**
- Frontend running on `http://localhost:5173`
- Backend running on `http://localhost:8000`
- Ollama running on `http://localhost:11434` with Mistral model

**Step-by-Step Test:**

1. **Open Browser**
   - Navigate to `http://localhost:5173`
   - Wait for "Chat initialized" message
   - Ensure no console errors (Ctrl+Shift+I)

2. **Record Audio**
   - Click the **blue microphone icon** on the left side
   - Speak clearly: *"What is rice farming?"*
   - Click the **red stop button** to stop recording
   - You should see: "Processing..." message

3. **Check Transcription**
   - In Browser DevTools Console, look for:
     ```
     [VoiceControls] Audio recorded, preparing to transcribe...
     [VoiceControls] Transcription result: {text: "what is rice farming?", status: "success"}
     [VoiceControls] Calling onTranscribed with text: ...
     ```

4. **Verify Auto-Submit**
   - The transcribed text should automatically appear in the chat
   - Message should auto-send without clicking the send button
   - Console should show: `[App] Handling message - useVoice: true`

5. **Check Backend Processing**
   - Watch Backend logs for:
     ```
     === CHAT SEND ENDPOINT ===
     [API] Sending message to session
     use_voice: true
     TTS requested, calling tts_service
     TTS generated successfully
     ```

6. **Verify Audio Response**
   - Chatbot response should appear in chat
   - A **green play button** (Volume2 icon) should appear next to response
   - Click the play button to hear the audio response

7. **Common Issues & Fixes**

   | Issue | Symptom | Solution |
   |-------|---------|----------|
   | No audio submission | Recording but nothing happens | Check console for "Transcription failed" - might be STT service issue |
   | Audio records but no text response | microphone works but chat stays empty | Check `/api/speech/transcribe` endpoint responds with text |
   | Text appears but no audio response | Message sends but no audio_url | Check if `use_voice: true` is being sent (console logs) |
   | No play button appears | Response shows but can't play audio | Check `/api/sound/audio/` files are being created in backend/static/audio/|
   | "Processing..." never stops | Spinner keeps spinning | Check backend logs for TTS errors with gTTS |

---

## Service Dependencies

### Frontend Endpoints Used
```
POST /api/speech/transcribe       - STT (Speech-to-Text)
  ├─ Input: audio file (WebM format)
  └─ Output: {"text": "...", "status": "success"}

POST /api/chat/send              - Chat endpoint  
  ├─ Input: {session_id, message, use_voice: true}
  └─ Output: {response, audio_url, ...}

GET /api/speech/audio/{filename} - Audio file serving
  ├─ Input: filename
  └─ Output: MP3 audio file
```

### Backend Services
```
stt_service.transcribe_audio()    - Uses speech_recognition library
tts_service.text_to_speech()      - Uses gTTS library
chat_service.chat()               - Uses Ollama Mistral LLM
```

### LLM Configuration (Optimized for GPU Stability)
```python
Temperature: 0.3       # Stability (lower = less random)
top_k: 10             # Capped token selection
top_p: 0.7            # Nucleus sampling limit
num_predict: 100      # Max tokens (critical for GPU RAM)
timeout: 60s          # Maximum generation time
```

---

## Audio Files Storage

Generated audio files are stored in:
```
backend/static/audio/response_YYYYMMDD_HHMMSS_MMMMMM.mp3
```

Files are MP3 format, approximately 50-200 KB per response, created on-demand.

---

## Critical Implementation Points

### ✅ Must Have: `use_voice` Flag
The entire audio response generation depends on this flow:
1. Frontend sets `use_voice: true` when sending transcribed messages
2. Backend checks `if request.use_voice:` before calling TTS
3. Frontend receives `audio_url` in response
4. Audio player displays and allows playback

Without this flag at any point, the TTS chain breaks and no audio is generated.

### ✅ Must Have: Auto-Submit After Transcription
The transcribed text must automatically send a message request (with `use_voice: true`). This ensures:
- No manual "Send" button click required
- Consistent voice request flow
- Better UX for voice-only input

### ✅ Must Have: Audio URL in Response
The backend response MUST include `audio_url` from TTS service:
```python
result["audio_url"] = tts_result["audio_url"]
```

Frontend displays audio player only when this URL exists.

---

## Performance Notes

- **STT Latency**: 2-5 seconds (depends on audio length and speech_recognition library)
- **LLM Generation**: 30-50 seconds (Ollama Mistral processing)
- **TTS Generation**: 5-10 seconds (gTTS API calls)
- **Total E2E Latency**: ~45-65 seconds per full audio query

This is normal for the first generation. Subsequent calls may be faster if caching is enabled.

---

## Troubleshooting Commands

```bash
# Check if all services are running
python -c "import requests; print('Backend:', requests.get('http://localhost:8000/api/health').status_code); print('Ollama:', requests.get('http://localhost:11434/api/tags').status_code)"

# Test STT endpoint
curl -X POST -F "file=@test_audio.wav" http://localhost:8000/api/speech/transcribe

# Check audio files generated
ls -lh backend/static/audio/

# Test TTS directly
python -c "from services.tts_service import TextToSpeechService; tts = TextToSpeechService(); print(tts.text_to_speech('Hello world'))"
```

---

## Success Criteria

✅ Farmer speaks query
✅ Audio transcribed to text appears in chat
✅ Message auto-submits with `use_voice: true`
✅ Backend processes normally and generates TTS
✅ Audio URL returned in response
✅ Play button available on response
✅ Farmer clicks play and hears chatbot's answer

**ALL ABOVE = AUDIO FEATURE WORKING! 🎙️**
