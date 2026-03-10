# 🚜 AISMIS Chatbot - Setup Instructions for New Installation

**Complete guide to download, install, and run the chatbot on your system**

---

## 📋 Prerequisites

Before starting, ensure you have:
- **Python 3.9+** installed ([Download](https://www.python.org/downloads/))
- **Node.js 18+** installed ([Download](https://nodejs.org/))
- **Git** installed ([Download](https://git-scm.com/))
- **Ollama** installed ([Download](https://ollama.ai/)) - for the AI model

### ✅ Verify Installation
```powershell
python --version    # Should show 3.9 or higher
node --version      # Should show 18 or higher
npm --version       # Should show 8 or higher
git --version       # Should show latest version
```

---

## 📥 Step 1: Clone the Repository

### Option A: If friend has Git access
```powershell
git clone <REPOSITORY_URL>
cd "Chatbot Fam 1"
```

### Option B: If downloading ZIP
1. Extract the ZIP file to your desired location
2. Open PowerShell and navigate to the project:
```powershell
cd "path/to/Chatbot Fam 1"
```

---

## 🔧 Step 2: Setup Backend (Python)

### 2.1 Create Virtual Environment
```powershell
# Navigate to project root
cd "path/to/Chatbot Fam 1"

# Create virtual environment
python -m venv .venv

# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# If you get execution policy error, run:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 2.2 Install Python Dependencies
```powershell
# Make sure .venv is activated (prompt should show (.venv))
pip install --upgrade pip

# Install all requirements
pip install -r requirements.txt
```

**⏱️ This may take 5-10 minutes as it downloads ML models**

### 2.3 Verify Backend Setup
```powershell
cd backend
python -c "import main; print('✓ Backend modules loaded successfully')"
cd ..
```

---

## 🎨 Step 3: Setup Frontend (React/Node.js)

### 3.1 Install Frontend Dependencies
```powershell
cd "Design Chatbot UI"
npm install
cd ..
```

**⏱️ This may take 5-10 minutes**

### 3.2 Verify Frontend Setup
```powershell
cd "Design Chatbot UI"
npm run build
cd ..
```

---

## 🚀 Step 4: Start the Services

### 4.1 Start Ollama (AI Model)
Ollama must be running first. Open a new PowerShell window:
```powershell
ollama serve
```

Wait for: `Listening on 127.0.0.1:11434`

### 4.2 Terminal 1: Start Backend

In first PowerShell window (from project root):
```powershell
.\.venv\Scripts\Activate.ps1
cd backend
python -m uvicorn main:app --reload --port 8000
```

**Wait for these messages:**
```
INFO:     Started server process [XXXX]
INFO:     Application startup complete
```

### 4.3 Terminal 2: Start Frontend

Open new PowerShell window, navigate to project:
```powershell
cd "Design Chatbot UI"
npm run dev
```

**You'll see:**
```
VITE v6.3.5 ready in XXX ms
Local:   http://localhost:5173/
```

---

## 🌐 Step 5: Access the Chatbot

### Open in Browser
```
http://localhost:5173/
```

### Backend API (if needed)
```
http://localhost:8000
```

---

## ✨ Features to Test

Once running, try these queries:

**1. Scheme Information**
```
"Tell me about PM-Kisan scheme"
```

**2. Price Query** ✅ (Now Working!)
```
"What is the current price of rice?"
```

**3. Weather Forecast**
```
"What will be the weather in Delhi?"
```

**4. Voice Input** (Click microphone icon)
- Speak in English, Hindi, or Marathi
- System will transcribe and respond

**5. Image Upload** (Drag & drop image for disease detection)

---

## 🛠️ Troubleshooting

### Issue: "Module not found" error
**Solution:**
```powershell
# Reinstall requirements
pip install -r requirements.txt --force-reinstall
```

### Issue: Port 8000 already in use
**Solution:**
```powershell
# Use different port
uvicorn main:app --reload --port 8001
# Then set BACKEND_URL=http://localhost:8001 in frontend
```

### Issue: Ollama not running
**Solution:**
```powershell
# Make sure Ollama is installed and running
# Run in separate terminal: ollama serve
# Download mistral model: ollama pull mistral
```

### Issue: Frontend shows blank page
**Solution:**
```powershell
# Clear cache and rebuild
cd "Design Chatbot UI"
Remove-Item -Recurse -Force node_modules
npm install
npm run dev
```

### Issue: "Chrome not found" for image analysis
**Solution:**
- This is optional for disease detection
- System will work without it

---

## 📁 Project Structure

```
Chatbot Fam 1/
├── backend/                 # FastAPI server
│   ├── main.py
│   ├── services/           # Chat, Price, Weather services
│   └── ... 
├── Design Chatbot UI/       # React frontend
│   ├── src/
│   ├── package.json
│   └── ...
├── .venv/                  # Virtual environment (auto-created)
├── requirements.txt        # Python dependencies
├── .gitignore             # Git exclusions
├── mand_price.csv         # Commodity prices data
├── schemes_export.csv     # Government schemes data
└── README.md              # Main documentation
```

---

## 🔌 API Endpoints (For Reference)

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/chat/new` | POST | Start new chat session |
| `/api/chat/send` | POST | Send message to chatbot |
| `/api/chat/sessions` | GET | Get chat history |
| `/api/weather/forecast` | POST | Get weather data |
| `/api/price/current` | GET | Get commodity prices |
| `/api/schemes/search` | GET | Search schemes |

---

## 📊 Database Files (Located in Root)

- **mand_price.csv** - 74 commodity price records across Indian states (Updated: 19-02-2026)
- **schemes_export.csv** - 110 government agricultural schemes

---

## 🌍 Environment Variables

The system uses default values, but you can customize by creating `.env`:

```env
# Backend
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=mistral
BACKEND_PORT=8000

# Frontend
VITE_BACKEND_URL=http://localhost:8000

# OpenWeather (optional)
OPENWEATHER_API_KEY=your_key_here

# Roboflow (optional, for image analysis)
ROBOFLOW_API_KEY=your_key_here
```

---

## 📝 First-Time Checklist

- [ ] Python 3.9+ installed
- [ ] Node.js 18+ installed
- [ ] Ollama installed and running
- [ ] Virtual environment created and activated
- [ ] Python dependencies installed (`pip install -r requirements.txt`)
- [ ] Frontend dependencies installed (`npm install`)
- [ ] Backend started successfully (port 8000)
- [ ] Frontend started successfully (port 5173)
- [ ] Can access http://localhost:5173/ in browser
- [ ] Chatbot responds to queries

---

## 💬 Support

If you encounter issues:
1. Check the **Troubleshooting** section above
2. Review backend logs (first terminal window)
3. Check browser console (F12 → Console tab)
4. Verify all services are running

---

## 🎯 Next Steps

Once everything is running:
1. Test all features listed in **Features to Test** section
2. Try voice input in different languages
3. Upload images for disease detection
4. Customize the system for your needs

**Happy farming! 🌾**
