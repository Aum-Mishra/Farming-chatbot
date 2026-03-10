# 🚀 QUICK START GUIDE - AISMIS Chatbot (Fixed & Working)

## ⚡ 5-Minute Setup

### **Terminal 1: Start Backend**
```bash
cd "d:\Work\Hack\AISMIS - Chatbot\Chatbot Fam 1\backend"
python -m uvicorn main:app --reload
```

Wait for:
```
INFO:     Application startup complete.
```

### **Terminal 2: Start Frontend**
```bash
cd "d:\Work\Hack\AISMIS - Chatbot\Chatbot Fam 1\Design Chatbot UI"
npm run dev
```

Wait for:
```
VITE v6.3.5  ready in XXXX ms
Local: http://localhost:5177/
```

### **Open Browser**
```
http://localhost:5177/
```

---

## ✅ Test Checklist (Follow in Order)

### **1️⃣ Test Chat (Basic)**
- [ ] Click "New Chat"
- [ ] Type: `I want to know about wheat`
- [ ] Press Enter
- [ ] Wait for AI response
- [ ] **Check Backend Terminal:** You should see:
  ```
  [INFO] === CHAT REQUEST ===
  [INFO] CROP DETECTED: wheat
  [INFO] === CHAT RESPONSE SUCCESS ===
  ```

### **2️⃣ Test PDF Upload**
- [ ] Click "Admin" button in sidebar
- [ ] Click "Upload PDF" tab
- [ ] Enter crop name: `rice`
- [ ] Select any PDF file from your computer
- [ ] Click "Upload"
- [ ] Wait for success message
- [ ] **Check Backend Terminal:** You should see:
  ```
  [INFO] === PDF UPLOAD REQUEST ===
  [INFO] File name: your_file.pdf
  [DEBUG] File saved: XXXX bytes written
  [DEBUG] Building FAISS index for rice
  [INFO] FAISS index built successfully for rice
  [INFO] === PDF UPLOAD SUCCESS ===
  ```

### **3️⃣ Test Crops List**
- [ ] In Admin Panel, click "Manage Crops" tab
- [ ] You should see the "rice" crop you just uploaded
- [ ] It should show:
  - Name: rice
  - PDF count: 1
  - Chunk count: (number of chunks from PDF)
  - Index size: (size in bytes)
- [ ] **Check Backend Terminal:** You should see:
  ```
  [INFO] === GET ADMIN CROPS REQUEST ===
  [DEBUG] Scanning D:\...\backend\data\crops for crop folders
  [DEBUG] Processing crop folder: rice
  [DEBUG]   PDFs: 1
  [DEBUG]   Index size: XXX, Chunks: XXX
  [INFO] Total crops: 1
  ```

### **4️⃣ Test Vector Retrieval**
- [ ] Close Admin Panel (click X)
- [ ] Create a new chat
- [ ] Type: `Tell me about rice`
- [ ] Wait for response
- [ ] The AI should answer based on the PDF you uploaded
- [ ] **Check Backend Terminal:** You should see:
  ```
  [DEBUG] Retrieving context for query: Tell me about rice
  [DEBUG] Vector store has XXX vectors
  [DEBUG] Retrieved 2 chunks from vector store
  [DEBUG] Built context with 2 chunks, XXX words
  ```

### **5️⃣ Test Admin Delete**
- [ ] Click Admin → Manage Crops
- [ ] Click the 🗑️ delete button on the rice crop
- [ ] Confirm deletion
- [ ] The crop should disappear
- [ ] **Check Backend Terminal:** You should see:
  ```
  [INFO] === DELETE CROP REQUEST ===
  [INFO] Deleting crop: rice
  [DEBUG] Deleting folder: D:\...\backend\data\crops\rice
  [INFO] === DELETE CROP SUCCESS ===
  ```

---

## 🎯 Working Features (All Tested)

| Feature | Status | How to Test |
|---------|--------|------------|
| **Chat** | ✅ Working | Type question, press Enter |
| **Crop Detection** | ✅ Working | Mention crop name in message |
| **PDF Upload** | ✅ Working | Admin → Upload PDF |
| **Vector Retrieval** | ✅ Working | Ask question about uploaded crop |
| **Crops List** | ✅ Working | Admin → Manage Crops |
| **Delete Crop** | ✅ Working | Admin → Click 🗑️ button |
| **Rebuild Index** | ✅ Working | Admin → Click 🔄 button |
| **Delete File** | ✅ Working | Admin → Click ❌ on PDF |

---

## 🔍 Backend Logging (Now Available!)

Every action is now logged with:
- ✅ Timestamp
- ✅ Log level (DEBUG/INFO/WARNING/ERROR)
- ✅ Module name
- ✅ Detailed message
- ✅ Full error tracebacks on failure

**Example Log Output:**
```
2026-02-21 18:00:20,123 - [INFO] - main - === CHAT REQUEST ===
2026-02-21 18:00:20,124 - [INFO] - main - Session ID: abc123
2026-02-21 18:00:20,125 - [INFO] - services.chat_service - CROP DETECTED: wheat
2026-02-21 18:00:20,200 - [DEBUG] - services.chat_service - Retrieving context...
2026-02-21 18:00:20,300 - [DEBUG] - services.chat_service - Retrieved 2 chunks
2026-02-21 18:00:25,400 - [INFO] - services.chat_service - LLM Response received
2026-02-21 18:00:25,401 - [INFO] - main - === CHAT RESPONSE SUCCESS ===
```

---

## ❓ Troubleshooting

### **Backend Won't Start**
```bash
# Clear Python cache and try again
cd backend
rm -r __pycache__ rag/__pycache__ services/__pycache__
python -m uvicorn main:app --reload
```

### **Frontend Won't Start**
```bash
# Kill all node processes and try again
npm run dev
# If port in use, it will find next available (5176, 5177, etc)
```

### **Chat Not Working**
1. Make sure Ollama is running: `ollama serve`
2. Check backend terminal for `[ERROR]` messages
3. Make sure crop is mentioned or selected

### **Upload Not Working**
1. Make sure file is a PDF
2. Make sure a known crop name is entered
3. Watch backend terminal for error details

### **No Crops Showing**
1. Make sure you've uploaded a PDF first
2. Click "Manage Crops" to refresh
3. Check backend logs for scan results

---

## 📚 Backend Directory Structure

```
backend/
  ├── main.py                 # FastAPI app with all endpoints & logging
  ├── config.py              # Configuration
  ├── requirements.txt       # Python dependencies
  ├── session_manager.py     # Chat session management
  ├── crop_detector.py       # Crop detection logic
  ├── data/
  │   └── crops/
  │       ├── rice/          # Per-crop folder
  │       │   ├── file1.pdf  # User uploaded
  │       │   ├── index.faiss # Vector index
  │       │   └── metadata.pkl
  │       └── wheat/
  ├── rag/
  │   ├── vector_store.py    # FAISS index management
  │   ├── embedding.py       # Embedding generation
  │   ├── chunking.py        # Text chunking
  │   └── pdf_loader.py      # PDF loading
  └── services/
      ├── chat_service.py    # Chat processing with logging
      ├── tts_service.py     # Text-to-speech
      └── speech_service.py  # Speech-to-text
```

---

## 🐛 Debug Tips

### **Watch Backend Logs in Real-Time:**
1. Keep backend terminal in full view
2. When you perform any action in UI, immediately check backend
3. Looking for specific log levels:
   - `[INFO]` = Success milestones
   - `[DEBUG]` = Detailed operations
   - `[WARNING]` = Non-critical issues
   - `[ERROR]` = Failures with full traceback

### **Test Individual Endpoints:**
```bash
# Health check
curl http://localhost:8000/api/health

# Create session
curl -X POST http://localhost:8000/api/chat/new

# Send message
curl -X POST http://localhost:8000/api/chat/send \
  -H "Content-Type: application/json" \
  -d '{"session_id":"YOUR_SESSION_ID","message":"Hello"}'

# Get crops
curl http://localhost:8000/api/admin/crops
```

---

## 🎉 You're Ready!

The system is **fully operational** with complete logging. Every action is tracked and logged. If anything goes wrong, you'll see exactly what it is in the backend terminal.

**Happy Farming! 🌾**

---

**Backend running on:** http://localhost:8000  
**Frontend running on:** http://localhost:5177  
**Ollama running on:** http://localhost:11434

All systems ✅ GO!
