# Setup Guide - Running the Chatbot with PyTorch Stack

## Quick Start (5 minutes)

### 1. Install Dependencies
```bash
cd "d:\Work\Hack\AISMIS - Chatbot\Chatbot Fam 1"

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate

# Install all dependencies (includes torch, transformers, faiss)
pip install -r requirements.txt
```

**Expected Output:**
- Torch 2.1.2 installation: ~2-3 minutes
- Sentence-Transformers 2.6.1: ~1 minute
- Combined: ~5-10 minutes depending on internet speed

### 2. Start Backend Server
```bash
cd backend

# Start FastAPI server
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Using device for embeddings: cuda (or cpu)
INFO:     Application startup complete
```

### 3. Start Ollama (Required for Chat)
```bash
# In a new terminal/PowerShell
ollama serve
```

**Expected Output:**
```
Starting Ollama server
Loaded model 'mistral'
```

**Note:** Ensure Ollama is installed. Download from: https://ollama.ai

### 4. Start Frontend (Optional)
```bash
# In a new terminal, from project root
cd "Design Chatbot UI"
npm run dev
```

**Expected Output:**
```
VITE v4.x ready in xxxx ms
➜  Local:   http://localhost:5173/
```

---

## Verify Installation

### Check GPU Support
```powershell
python -c "import torch; print(f'CUDA Available: {torch.cuda.is_available()}')"
```

**Expected Output:**
- GPU systems: `CUDA Available: True`
- CPU systems: `CUDA Available: False` (normal, still works)

### Check Embedding Model
```powershell
python -c "from backend.rag.embedding import EmbeddingModel; m = EmbeddingModel(); print(f'Device: {m.device}')"
```

**Expected Output:**
- GPU: `Device: cuda`
- CPU: `Device: cpu`

### Check Faster-Whisper
```powershell
python -c "from faster_whisper import WhisperModel; m = WhisperModel('base', device='auto'); print('Faster-Whisper ready')"
```

**Expected Output:**
```
Faster-Whisper ready
```

---

## API Endpoints Reference

### Chat Management
```bash
# Create new chat session
POST /api/chat/new
Response: {"session_id": "...", "status": "created"}

# Send message (GPU-accelerated search)
POST /api/chat/send
{
  "session_id": "...",
  "message": "Which crops grow well in winter?",
  "use_voice": false
}

# Get session messages
GET /api/chat/session/{session_id}

# Get all sessions
GET /api/chat/sessions

# Delete session
DELETE /api/chat/session/{session_id}
```

### Admin: PDF Management (GPU-Accelerated Indexing)
```bash
# Upload PDF (triggers GPU embedding generation)
POST /api/admin/upload-pdf
Content-Type: multipart/form-data
- crop: wheat
- file: sample.pdf

# Get crop documents
GET /api/admin/crop/{crop}/documents

# Delete document (rebuilds index with GPU)
DELETE /api/admin/crop/{crop}/document/{filename}
```

### Crops
```bash
# Get all known crops
GET /api/crops

# Get crops with uploaded documents
GET /api/crops/available
```

### Speech (Faster-Whisper)
```bash
# Transcribe audio
POST /api/speech/transcribe
- file: audio.mp3
```

### Text-to-Speech
```bash
# Convert response to audio
POST /api/speech/tts
{"text": "Hello farmer!"}
```

---

## Performance Tips

### For GPU Users (NVIDIA)
1. **Ensure CUDA 11.8+** is installed
2. **GPU Memory:** 4GB minimum (8GB+ recommended)
3. **Batch Processing:** Automatically optimized in embedding.py
4. **Monitor:** Use `nvidia-smi` to watch GPU utilization

### For CPU Users
1. **RAM:** 8GB+ recommended
2. **CPU:** Multi-core processors faster (4+ cores ideal)
3. **Performance:** Slightly slower than GPU but fully functional
4. **Fallback:** Completely automatic, no configuration needed

### Optimization Recommendations
- **Embedding Batch Size:** 32 (in embedding.py) - increase if GPU RAM > 8GB
- **Vector Search:** Use top_k=3 (in config.py) - adjust as needed
- **Session History:** Keep up to 5 messages (in config.py)

---

## Troubleshooting

### Problem: "No module named 'torch'"
```bash
# Solution: Reinstall requirements
pip install --upgrade torch torchvision torchaudio
pip install -r requirements.txt
```

### Problem: "CUDA out of memory"
```bash
# Solution 1: Reduce batch size in embedding.py
batch_size=16  # was 32

# Solution 2: Use CPU mode (fallback)
# Auto-fallback will activate

# Solution 3: Restart backend to clear GPU memory
```

### Problem: "Slower embeddings than expected"
```bash
# Check if using CPU (should show in startup logs)
# If on GPU but slow:
1. Check GPU with: nvidia-smi
2. Monitor during PDF upload: watch nvidia-smi
3. Consider reducing concurrent processes
```

### Problem: "TTS fails with gTTSError"
```bash
# Solution: Built-in retry mechanism
# System automatically retries with slower speed
# If still fails:
1. Check internet connection
2. Try with different text
3. Check gTTS logs
```

### Problem: "Ollama connection error"
```bash
# Solution: Start Ollama
ollama serve

# Or check if port 11434 is available
netstat -ano | findstr 11434
```

---

## Directory Structure After Setup

```
Chatbot Fam 1/
├── requirements.txt          # ✅ Install these dependencies
├── backend/
│   ├── main.py               # FastAPI app
│   ├── config.py             # Configuration
│   ├── crop_detector.py       # Crop detection
│   ├── session_manager.py     # Session management
│   ├── rag/
│   │   ├── embedding.py       # ✅ GPU-accelerated
│   │   ├── vector_store.py    # ✅ FAISS with GPU support
│   │   ├── chunking.py        # Text chunking
│   │   └── pdf_loader.py      # PDF extraction
│   ├── services/
│   │   ├── chat_service.py    # RAG chat orchestration
│   │   ├── speech_service.py  # ✅ Faster-Whisper STT
│   │   └── tts_service.py     # ✅ Enhanced gTTS
│   ├── data/
│   │   └── crops/             # Crop document storage
│   │       └── wheat/         # (created on first upload)
│   │           ├── document.pdf
│   │           ├── index.faiss # GPU-searchable index
│   │           └── metadata.pkl
│   └── static/
│       └── audio/             # Generated speech files
├── Design Chatbot UI/         # Frontend (Vite + React)
├── guidelines/                # Documentation
└── CHANGELOG.md              # ✅ New - Version history
```

---

## First Run Workflow

### Step 1: Upload a Crop Document
```bash
# Prepare: Find or create a PDF about wheat farming
# Upload via API or web interface
POST /api/admin/upload-pdf
- crop: wheat
- file: wheat_farming_guide.pdf

# ✅ Backend will:
# 1. Extract text from PDF
# 2. Chunk into overlapping pieces
# 3. Generate embeddings (with GPU acceleration)
# 4. Build FAISS index (with GPU acceleration)
# 5. Save for quick retrieval
```

### Step 2: Start a Chat
```bash
# Create session
POST /api/chat/new → session_id: abc123

# Send question about wheat
POST /api/chat/send
{
  "session_id": "abc123",
  "message": "How do I grow wheat in winter?"
}

# ✅ Backend will:
# 1. Detect crop: "wheat"
# 2. Embed your question (GPU)
# 3. Search uploaded documents (GPU)
# 4. Send relevant context to Ollama
# 5. Get response from Mistral
# 6. Return answer with optional audio
```

### Step 3: Optional - Enable Voice
```bash
# Get TTS audio
POST /api/chat/send with "use_voice": true
# Response includes:
# - "response": "Your answer..."
# - "audio_url": "/static/audio/response_20240124_120000.mp3"
```

---

## Performance Expectations

### PDF Indexing (10 documents, ~50 pages each)
- **GPU (RTX 3060):** ~5-10 seconds
- **GPU (RTX 4090):** ~2-3 seconds
- **CPU (8-core):** ~30-40 seconds
- **CPU (4-core):** ~60+ seconds

### Query Response (retrieval + generation)
- **GPU System:** ~2-3 seconds total
- **CPU System:** ~5-10 seconds total

**Note:** Times include Ollama response generation. Network latency may add seconds.

---

## Next Steps

1. ✅ **Installation:** Complete steps above
2. ✅ **Verification:** Run GPU/embedding checks
3. ✅ **Load Documents:** Upload crop PDFs
4. ✅ **Test Chat:** Send queries, verify responses
5. ✅ **Enable Voice:** Test TTS (optional)

---

## Support & Resources

**Documentation:**
- [guidelines/Guidelines.md](../guidelines/Guidelines.md) - System design
- [CHANGELOG.md](../CHANGELOG.md) - Update history
- [README.md](../README.md) - Project overview

**External Resources:**
- [PyTorch Documentation](https://pytorch.org/docs/stable/index.html)
- [Sentence-Transformers](https://www.sbert.net/)
- [FAISS Tutorial](https://github.com/facebookresearch/faiss/tree/main/docs)
- [Faster-Whisper](https://github.com/openai/whisper)
- [Ollama Getting Started](https://ollama.ai)

---

**Status:** ✅ Ready to Deploy
**Last Updated:** 2024
**Python Version:** 3.8+
**PyTorch Version:** 2.1.2 (with CUDA support)
