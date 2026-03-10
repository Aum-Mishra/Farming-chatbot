import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CROPS_DIR = DATA_DIR / "crops"
AUDIO_DIR = BASE_DIR / "static" / "audio"
PROMPTS_DIR = BASE_DIR / "prompts"
TEMP_DIR = BASE_DIR / "temp"

# Ensure directories exist
CROPS_DIR.mkdir(parents=True, exist_ok=True)
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
TEMP_DIR.mkdir(parents=True, exist_ok=True)

# Ollama Configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = "mistral"
OLLAMA_TIMEOUT = 70  # Timeout for Ollama requests (mistral takes ~50s typically)

# RAG Configuration
TOP_K_RETRIEVAL = 2  # Reduced from 3 for faster retrieval
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# LLM Configuration
LLM_TEMPERATURE = 0.3  # Lower temp for more consistent/faster responses
MAX_CONTEXT_WORDS = 2000  # Limit context to reduce processing time

# Session Configuration
MAX_MESSAGES_PER_SESSION = 5

# API Configuration
API_HOST = "0.0.0.0"
API_PORT = 8000
API_DEBUG = True

# CORS Configuration
ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:5174",
    "http://localhost:5175",
    "http://localhost:5176",
    "http://localhost:5177",
    "http://localhost:5178",
    "http://localhost:5179",
    "http://localhost:5180",
    "http://localhost:5181",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:5174",
    "http://127.0.0.1:5175",
    "http://127.0.0.1:5176",
    "http://127.0.0.1:5177",
    "http://127.0.0.1:5178",
    "http://127.0.0.1:5179",
    "http://127.0.0.1:5180",
    "http://127.0.0.1:5181",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

# Known crops for detection
KNOWN_CROPS = [
    "wheat",
    "rice",
    "corn",
    "maize",
    "cotton",
    "sugarcane",
    "potato",
    "tomato",
    "onion",
    "chilli",
    "pepper",
    "cabbage",
    "lettuce",
    "carrot",
    "bean",
    "pea",
    "cucumber",
    "squash",
    "pumpkin",
    "melon",
    "watermelon",
    "apple",
    "mango",
    "banana",
    "orange",
    "lemon",
    "grape",
    "strawberry",
    "coconut",
    "tea",
    "coffee",
    "cacao",
    "turmeric",
    "ginger",
    "garlic",
    "mustard",
    "sesame",
    "sunflower",
    "soybean",
]
