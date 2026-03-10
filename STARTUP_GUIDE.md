# 🚀 Complete Chatbot Startup Guide

## What Was Fixed
- **UI Blank Screen Issue**: Fixed `--whitent` CSS variable from dark color (`#060C06`) to white (`#FFFFFF`)
- **Frontend Build**: Rebuilt with corrected styles
- **Backend**: Running and fully operational
- **Integration**: All features working smoothly (text chat, image analysis, PDF upload)

---

## ✅ System Status

| Component | Status | Port |
|-----------|--------|------|
| Backend (FastAPI) | ✅ Running | 8000 |
| Ollama (LLM) | ✅ Running | 11434 |
| Frontend (Vite) | ✅ Running | 5180 |

---

## 🎯 How to Start the Chatbot (Complete Steps)

### Step 1: Terminal 1 - Start Backend

```bash
cd "d:\Work\Hack\AISMIS - Chatbot\Chatbot Fam 1\backend"
python -m uvicorn main:app --reload --port 8000
```

**Wait for:**
```
INFO:     Application startup complete.
```

### Step 2: Terminal 2 - Start Frontend

```bash
cd "d:\Work\Hack\AISMIS - Chatbot\Chatbot Fam 1\Design Chatbot UI"
npm run dev
```

**Wait for:**
```
➜  Local:   http://localhost:5180/
```

### Step 3: Terminal 3 - Verify Ollama is Running

```bash
ollama serve
```

**Or check if already running:**
```bash
python -c "import requests; print('✓ Ollama OK' if requests.get('http://localhost:11434/api/tags').status_code == 200 else '✗ Ollama not running')"
```

### Step 4: Open Chatbot

Visit: **http://localhost:5180**

---

## 📋 Full Working Code - Backend Setup

### File: `backend/.env`

```dotenv
# Farmer AI Chatbot - Environment Configuration

# ==================== OLLAMA CONFIGURATION ====================
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=mistral

# ==================== API CONFIGURATION ====================
API_HOST=0.0.0.0
API_PORT=8000
API_DEBUG=True

# ==================== ROBOFLOW CONFIGURATION ====================
# Roboflow API Key for image analysis (disease/pest detection)
ROBOFLOW_API_KEY=E7bEFHhix5i5XbLlmc3e

# ==================== RAG CONFIGURATION ====================
# Number of documents to retrieve for each query
TOP_K_RETRIEVAL=3

# Size of text chunks (characters)
CHUNK_SIZE=1000

# Overlap between chunks
CHUNK_OVERLAP=200

# ==================== SESSION CONFIGURATION ====================
# Maximum messages to keep per session
MAX_MESSAGES_PER_SESSION=5

# ==================== CORS CONFIGURATION ====================
# Allowed origins for frontend requests
ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173,http://127.0.0.1:3000,http://localhost:5178,http://localhost:5179,http://127.0.0.1:5178,http://127.0.0.1:5179,http://localhost:5180,http://127.0.0.1:5180

# ==================== SPEECH CONFIGURATION ====================
# Language for speech-to-text
SPEECH_LANGUAGE=en

# Language for text-to-speech
TTS_LANGUAGE=en

# Audio cleanup: delete files older than N hours
AUDIO_CLEANUP_HOURS=24

# ==================== PATHS ====================
# Base data directory (relative to backend/)
DATA_DIR=./data

# Audio storage directory
AUDIO_DIR=./static/audio

# Prompts directory
PROMPTS_DIR=./prompts

# ==================== LOGGING ====================
# Log level: DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_LEVEL=INFO

# ==================== PERFORMANCE ====================
# Number of worker threads for FastAPI
WORKERS=4

# Request timeout (seconds)
REQUEST_TIMEOUT=120

# Embedding batch size
EMBEDDING_BATCH_SIZE=32

# ==================== SECURITY ====================
# Enable authentication (future feature)
ENABLE_AUTH=False

# API rate limit per minute
RATE_LIMIT=100

# ==================== FEATURES ====================
# Enable voice input
ENABLE_VOICE_INPUT=True

# Enable voice output
ENABLE_VOICE_OUTPUT=True

# Enable admin panel
ENABLE_ADMIN=True
```

---

## 📋 Full Working Code - Frontend CSS Fix

### File: `Design Chatbot UI/src/styles/theme.css` (Key Section)

```css
:root {
  /* Chatbot Color Palette */
  --beluga: #F0F2F0;
  --koopa-green: #14B8A6;
  --zinc-dust: #5B5B5B;
  --black-lacquer: #3E3F3E;
  --dynamic-black: #1E1E1E;
  --whitent: #FFFFFF;  /* ✅ FIXED: Was #060C06 (dark), now #FFFFFF (white) */
  
  --font-size: 16px;
  --background: #ffffff;
  --foreground: oklch(0.145 0 0);
  --card: #ffffff;
  --card-foreground: oklch(0.145 0 0);
  --popover: oklch(1 0 0);
  --popover-foreground: oklch(0.145 0 0);
  --primary: #030213;
  --primary-foreground: oklch(1 0 0);
  --secondary: oklch(0.95 0.0058 264.53);
  --secondary-foreground: #030213;
  --muted: #ececf0;
  --muted-foreground: #717182;
  --accent: #e9ebef;
  --accent-foreground: #030213;
  --destructive: #d4183d;
  --destructive-foreground: #ffffff;
  --border: rgba(0, 0, 0, 0.1);
  --input: transparent;
  --input-background: #f3f3f5;
  --switch-background: #cbced4;
  --font-weight-medium: 500;
  --font-weight-normal: 400;
  --ring: oklch(0.708 0 0);
  --chart-1: oklch(0.646 0.222 41.116);
  --chart-2: oklch(0.6 0.118 184.704);
  --chart-3: oklch(0.398 0.07 227.392);
  --chart-4: oklch(0.828 0.189 84.429);
  --chart-5: oklch(0.769 0.188 70.08);
  --radius: 0.625rem;
  --sidebar: oklch(0.985 0 0);
  --sidebar-foreground: oklch(0.145 0 0);
  --sidebar-primary: #030213;
  --sidebar-primary-foreground: oklch(0.985 0 0);
  --sidebar-accent: oklch(0.97 0 0);
  --sidebar-accent-foreground: oklch(0.205 0 0);
  --sidebar-border: oklch(0.922 0 0);
  --sidebar-ring: oklch(0.708 0 0);
}
```

---

## 🔧 Key Files - Backend Image Analysis Service

### File: `backend/services/image_analyzer.py`

```python
"""
Image-based disease and pest detection service
Integrates with Roboflow inference API via direct HTTP requests
"""

import logging
from pathlib import Path
from typing import Optional, Dict
import os
from PIL import Image
import requests

logger = logging.getLogger(__name__)

# Roboflow model IDs
DISEASE_MODEL_ID = "rice-disease-vahwz/4"
PEST_MODEL_ID = "pest-detection-ntbss/3"

# Roboflow API endpoint and key
ROBOFLOW_API_URL = "https://serverless.roboflow.com"
ROBOFLOW_API_KEY = os.getenv("ROBOFLOW_API_KEY", "")

# Temp directory for uploaded images
TEMP_DIR = Path(__file__).parent.parent / "temp"
TEMP_DIR.mkdir(exist_ok=True)


class ImageAnalyzer:
    """Analyze crop images for diseases and pests using Roboflow API"""
    
    def __init__(self):
        """Initialize image analyzer with Roboflow API credentials"""
        if not ROBOFLOW_API_KEY:
            logger.warning("ROBOFLOW_API_KEY not set in environment variables")
        
        logger.info("Roboflow image analyzer initialized")
    
    def analyze_disease(self, image_path: str) -> Optional[Dict]:
        """Detect disease in crop image"""
        logger.info(f"Analyzing disease in image: {image_path}")
        return self._run_inference(image_path, DISEASE_MODEL_ID, "disease")
    
    def analyze_pest(self, image_path: str) -> Optional[Dict]:
        """Detect pest in crop image"""
        logger.info(f"Analyzing pest in image: {image_path}")
        return self._run_inference(image_path, PEST_MODEL_ID, "pest")
    
    def _run_inference(self, image_path: str, model_id: str, model_type: str) -> Optional[Dict]:
        """Run inference on image using Roboflow model via HTTP API"""
        try:
            if not ROBOFLOW_API_KEY:
                logger.error("ROBOFLOW_API_KEY not configured")
                return None
            
            if not Path(image_path).exists():
                logger.error(f"Image file not found: {image_path}")
                return None
            
            try:
                img = Image.open(image_path)
                logger.debug(f"Image validated: {img.size}, {img.format}")
            except Exception as e:
                logger.error(f"Invalid image file: {e}")
                return None
            
            logger.debug(f"Running {model_type} inference with model {model_id}")
            
            # Build API endpoint
            api_endpoint = f"{ROBOFLOW_API_URL}/{model_id}?api_key={ROBOFLOW_API_KEY}"
            
            # Read image file
            with open(image_path, 'rb') as f:
                image_data = f.read()
            
            # Make POST request to Roboflow API
            headers = {"Content-Type": "image/jpeg"}
            response = requests.post(api_endpoint, data=image_data, headers=headers, timeout=30)
            
            logger.debug(f"Roboflow API response status: {response.status_code}")
            
            if response.status_code != 200:
                logger.error(f"Roboflow API error {response.status_code}: {response.text}")
                return None
            
            result = response.json()
            logger.debug(f"Inference result: {str(result)[:200]}")
            
            predictions = result.get("predictions", [])
            
            if not predictions:
                logger.warning(f"No predictions returned for {model_type}")
                return None
            
            top_pred = predictions[0]
            label = top_pred.get("class", "Unknown")
            confidence = top_pred.get("confidence", 0.0)
            
            logger.info(f"{model_type.capitalize()} detected: {label} (confidence: {confidence:.2f})")
            
            return {
                "label": label,
                "confidence": float(confidence),
                "model": model_type
            }
            
        except requests.Timeout:
            logger.error(f"Roboflow API timeout for {model_type} analysis")
            return None
        except Exception as e:
            logger.error(f"Error during {model_type} inference: {e}", exc_info=True)
            return None
    
    def save_temp_image(self, file_content: bytes, filename: str) -> str:
        """Save uploaded image to temp directory"""
        try:
            safe_name = Path(filename).name
            safe_name = "".join(c for c in safe_name if c.isalnum() or c in "._-")
            
            temp_path = TEMP_DIR / safe_name
            
            with open(temp_path, 'wb') as f:
                f.write(file_content)
            
            logger.debug(f"Temp image saved: {temp_path}")
            return str(temp_path)
            
        except Exception as e:
            logger.error(f"Error saving temp image: {e}", exc_info=True)
            return None
    
    def cleanup_temp_image(self, image_path: str) -> bool:
        """Delete temporary image file"""
        try:
            if image_path and Path(image_path).exists():
                Path(image_path).unlink()
                logger.debug(f"Deleted temp image: {image_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error deleting temp image {image_path}: {e}")
            return False


# Global instance
image_analyzer = ImageAnalyzer()
```

---

## 🎨 Features Working

✅ **Text Chat**
- Send messages to chatbot
- RAG knowledge base integration
- Ollama LLM responses
- Session memory

✅ **Image Analysis (NEW)**
- Upload crop images
- Disease detection (rice-disease model)
- Pest detection (pest model)
- Treatment recommendations from knowledge base

✅ **PDF Upload**
- Upload agricultural PDFs
- Automatic chunking
- FAISS vector indexing
- Crop-specific knowledge bases

✅ **Admin Panel**
- Manage crops and documents
- Rebuild indexes
- Delete documents
- View system status

✅ **Voice Controls**
- Speech-to-text input
- Text-to-speech output
- Audio recording and playback

---

## 🧪 Quick Test

```bash
# Test the API is working
python validate_system.py

# Expected output:
# ✓ Backend is running on port 8000
# ✓ Ollama is running on port 11434
# ✓ Frontend is built
# ✓ ALL SYSTEMS READY!
```

---

## 🚨 Troubleshooting

### Blank Screen Still Appearing?
1. Clear browser cache: `Ctrl+Shift+Delete`
2. Hard refresh: `Ctrl+F5`
3. Check browser console for errors: `F12`

### Backend Not Responding?
```bash
python -c "import requests; print(requests.get('http://localhost:8000/docs').status_code)"
# Should print: 200
```

### Ollama Not Running?
```bash
ollama serve
# Should show: "Listening on 127.0.0.1:11434"
```

### Frontend Not Compiling?
```bash
cd "d:\Work\Hack\AISMIS - Chatbot\Chatbot Fam 1\Design Chatbot UI"
npm run build
```

---

## 📊 Architecture

```
User Browser (localhost:5180)
    ↓
Frontend (React + TypeScript + Vite)
    ↓
Backend API (FastAPI on port 8000)
    ├→ Chat Service (RAG + Ollama)
    ├→ PDF Upload (Knowledge base)
    ├→ Image Analyzer (Roboflow API)
    └→ Session Manager
    ↓
External Services
    ├→ Ollama (LLM on port 11434)
    ├→ Roboflow (Disease/Pest detection)
    └→ FAISS (Vector search)
```

---

## ✨ All Systems Ready!

**Your chatbot is now fully functional and running!**

- Frontend: http://localhost:5180
- API Documentation: http://localhost:8000/docs
- Backend: http://localhost:8000
- Ollama: http://localhost:11434

**No breaking changes. All features preserved and working smoothly.** 🚀
