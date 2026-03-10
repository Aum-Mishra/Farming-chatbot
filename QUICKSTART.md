# Quick Start Guide - Farmer AI Chatbot

Get the system running in 5 minutes!

## ⚡ Quick Setup

### 1. Prepare Ollama (2 minutes)
```bash
# Install from https://ollama.ai or update if already installed
ollama serve

# In another terminal:
ollama pull mistral
```

### 2. Setup Python Backend (2 minutes)
```bash
# Navigate to project root
cd "d:\Work\Hack\AISMIS - Chatbot\Chatbot Fam 1"

# Create & activate virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt
```

### 3. Setup Frontend (1 minute)
```bash
cd "Design Chatbot UI"
npm install
cd ..
```

## 🎬 Run Everything

### Terminal 1: Ollama (already running)
```bash
ollama serve
```

### Terminal 2: Backend
```bash
# From project root with venv active
python backend/main.py
# Visit http://localhost:8000/docs
```

### Terminal 3: Frontend
```bash
cd "Design Chatbot UI"
npm run dev
# Visit http://localhost:5173
```

## 🎯 First Time Use

### Step 1: Upload a Document
1. Open http://localhost:5173
2. Click **"Admin Panel"** (top of sidebar)
3. Select **"wheat"** from dropdown
4. Upload a PDF about wheat farming
5. Wait for "Successfully uploaded" message

### Step 2: Ask a Question
1. Click **"New Chat"**
2. Type: "How do I grow wheat?"
3. Wait for response (first time: 30 seconds)
4. Try voice input: Click microphone → speak → send

### Step 3: Try Voice Output
1. In Development: Response auto-plays if enabled
2. Or click speaker icon to play response

## ✅ Verification Checklist

- [ ] Ollama running on port 11434
- [ ] Backend running on port 8000
- [ ] Frontend running on port 5173
- [ ] Can see API docs at http://localhost:8000/docs
- [ ] Admin Panel accessible in UI
- [ ] Can upload PDF
- [ ] Can send message and get response
- [ ] Can switch between sessions
- [ ] Can use voice input

## 📋 Default Crops for Testing

Try with these readily available crops:
- wheat
- rice
- corn
- cotton
- potato
- tomato
- onion

## 🆘 Troubleshooting

### Backend won't connect to Ollama
```bash
# Check Ollama is running
curl http://localhost:11434/api/tags

# If error, restart Ollama:
ollama serve
```

### PDF upload fails
- Make sure PDF is valid (not corrupted)
- Try a simple PDF first
- Check backend logs for errors

### Frontend can't reach API
- Check API port: http://localhost:8000/health
- Check CORS settings in config.py
- Try clearing browser cache

### Voice features not working
- Make sure `openai-whisper` is installed
- Try text input instead
- Check microphone permissions

## 📊 System Resources

- **RAM**: ~500MB (with 1 active document)
- **Storage**: ~2GB for Mistral model + indices
- **Network**: 15-20KB per request
- **CPU**: Spike during response generation

## 🔗 Important URLs

| Service | URL | Purpose |
|---------|-----|---------|
| Frontend | http://localhost:5173 | Main UI |
| API | http://localhost:8000 | Backend REST API |
| API Docs | http://localhost:8000/docs | Interactive API docs |
| Ollama | http://localhost:11434 | LLM endpoint |
| Health Check | http://localhost:8000/api/health | System status |

## 📦 Project Structure

All files organized in:
```
Chatbot Fam 1/
├── backend/               ← Python backend (NEW)
├── Design Chatbot UI/     ← React frontend (MODIFIED)
├── requirements.txt       ← Python dependencies (NEW)
└── README.md             ← Full documentation (NEW)
```

## 🎓 Next Steps

After basic setup, explore:
1. Upload multiple PDFs for one crop
2. Create multiple sessions and switch between them
3. Use voice input for questions
4. Check API responses: http://localhost:8000/docs
5. Review backend logs for debugging

## ❓ Need Help?

See full README.md for:
- Detailed installation steps
- API endpoint documentation
- Architecture explanation
- Advanced configuration
- Performance tuning
- Troubleshooting guide

## 📱 Using the UI

### Sidebar (Left)
- **Admin Panel**: Upload PDFs for crops
- **New Chat**: Start fresh conversation
- **Chat History**: View/switch previous chats
- **Current Crop**: Shows active crop for current session

### Chat Area (Main)
- **Type**: Ask questions about crops
- **Microphone**: Record voice input
- **Send**: Submit question
- **Voice Output**: Speaker icon for audio responses

### Session Memory
- Auto-detects crop from your question
- Remembers last 5 messages
- Each session independent
- Switch between sessions in sidebar

## ⚙️ Common Commands

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Check backend health
curl http://localhost:8000/api/health

# Get all available crops
curl http://localhost:8000/api/crops

# Get crops with uploaded documents
curl http://localhost:8000/api/crops/available

# Create new chat session
curl -X POST http://localhost:8000/api/chat/new
```

## 🎉 That's it!

You now have a fully functional Farmer AI Chatbot running locally. Enjoy!

---

**Version**: 1.0.0  
**Last Updated**: 2026-02-21
