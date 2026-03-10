from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from pathlib import Path
import tempfile
import shutil
import sys
import logging

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - [%(levelname)s] - %(name)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Add backend to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))
sys.path.insert(0, str(backend_dir / "rag"))
sys.path.insert(0, str(backend_dir / "services"))

logger.info(f"Backend directory: {backend_dir}")

from config import API_HOST, API_PORT, API_DEBUG, ALLOWED_ORIGINS, CROPS_DIR
from session_manager import session_manager
from crop_detector import crop_detector
from services.chat_service import chat_service
from services.tts_service import tts_service
from services.speech_service import stt_service
from services.translation_service import translation_service
from services.image_analyzer import image_analyzer
from services.weather_service import weather_service
from rag.vector_store import VectorStore
from rag.pdf_loader import PDFLoader

logger.info("All imports successful")

# Initialize FastAPI app
app = FastAPI(
    title="Farmer AI Chatbot",
    description="Crop-specific RAG chatbot for farmers",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for audio
static_dir = backend_dir / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


# ===================== Pydantic Models =====================

class MessageRequest(BaseModel):
    session_id: str
    message: str
    use_voice: Optional[bool] = False
    language: Optional[str] = 'en'


class NewChatRequest(BaseModel):
    crop: Optional[str] = None


class SwitchCropRequest(BaseModel):
    session_id: str
    crop: str


class GetSessionResponse(BaseModel):
    session_id: str
    messages: List[dict]
    current_crop: Optional[str]


# ===================== Chat Endpoints =====================

@app.post("/api/chat/new")
async def new_chat(request: Optional[NewChatRequest] = None):
    """Create a new chat session"""
    logger.info(f"=== NEW CHAT REQUEST ===")
    try:
        session_id = session_manager.create_session()
        logger.info(f"Session created: {session_id}")

        if request and request.crop:
            logger.debug(f"Crop requested: {request.crop}")
            if crop_detector.is_crop_valid(request.crop):
                session_manager.set_current_crop(session_id, request.crop.lower())
                logger.info(f"Crop set for session: {request.crop.lower()}")

        logger.info(f"=== NEW CHAT SUCCESS ===")
        return {
            "session_id": session_id,
            "status": "created"
        }
    except Exception as e:
        logger.error(f"New chat error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat/send")
async def send_message(request: MessageRequest):
    """Send a message and get response"""
    logger.info(f"=== CHAT SEND ENDPOINT ===")
    logger.info(f"Session ID: {request.session_id}")
    logger.info(f"Message: {request.message[:100]}...")
    logger.info(f"Language: {request.language}")
    
    try:
        # Translate message from user language to English if needed
        user_message = request.message
        user_language = request.language or 'en'
        
        if user_language != 'en':
            logger.debug(f"Translating from {user_language} to English...")
            trans_result = translation_service.translate(user_message, source_lang=user_language, target_lang='en')
            if not trans_result.get('error'):
                user_message = trans_result['translated_text']
                logger.debug(f"Translated message: {user_message[:100]}...")
            else:
                logger.warning(f"Translation failed: {trans_result.get('error')}")
                # Continue with original message if translation fails
        
        # Process message (in English)
        logger.debug(f"Calling chat_service.chat() with message in English")
        result = chat_service.chat(request.session_id, user_message)
        logger.debug(f"Chat service returned: {str(result)[:100]}...")

        if "error" in result:
            logger.warning(f"Chat service returned error: {result['error']}")
            return result

        # Translate response back to user language if needed
        if user_language != 'en':
            logger.debug(f"Translating response from English to {user_language}...")
            trans_result = translation_service.translate(result["response"], source_lang='en', target_lang=user_language)
            if not trans_result.get('error'):
                result["response"] = trans_result['translated_text']
                logger.debug(f"Translated response: {result['response'][:100]}...")
            else:
                logger.warning(f"Response translation failed: {trans_result.get('error')}")
                # Keep English response if translation fails

        # Generate TTS if requested (in target language)
        if request.use_voice:
            logger.debug(f"TTS requested in language {user_language}, calling tts_service")
            tts_result = tts_service.text_to_speech(result["response"], language=user_language)
            if not tts_result.get("error"):
                # Convert relative URL to full URL
                audio_url = tts_result["audio_url"]
                full_audio_url = f"http://localhost:8000{audio_url}"
                result["audio_url"] = full_audio_url
                logger.debug(f"TTS generated successfully: {full_audio_url}")
            else:
                logger.warning(f"TTS failed: {tts_result.get('error')}")

        logger.info(f"=== CHAT SEND SUCCESS ===")
        return result

    except Exception as e:
        logger.error(f"Chat send error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/chat/session/{session_id}")
async def get_session(session_id: str):
    """Get all messages from a session"""
    try:
        result = chat_service.get_session_messages(session_id)
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/chat/sessions")
async def get_all_sessions():
    """Get all active sessions"""
    try:
        sessions = session_manager.get_all_sessions()
        return {
            "sessions": sessions,
            "total": len(sessions)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/chat/session/{session_id}")
async def delete_session(session_id: str):
    """Delete a session"""
    try:
        session_manager.delete_session(session_id)
        return {"status": "deleted", "session_id": session_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat/switch-crop")
async def switch_crop(request: SwitchCropRequest):
    """Switch crop for a session"""
    try:
        if not crop_detector.is_crop_valid(request.crop):
            raise HTTPException(status_code=400, detail=f"Unknown crop: {request.crop}")

        session_manager.set_current_crop(request.session_id, request.crop.lower())

        return {
            "status": "switched",
            "session_id": request.session_id,
            "crop": request.crop.lower()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ===================== Crop Management Endpoints =====================

@app.get("/api/crops")
async def get_crops():
    """Get list of all known crops"""
    try:
        crops = crop_detector.get_known_crops()
        return {
            "crops": crops,
            "total": len(crops)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/crops/available")
async def get_available_crops():
    """Get crops that have documents uploaded"""
    try:
        available_crops = []

        if CROPS_DIR.exists():
            for crop_folder in CROPS_DIR.iterdir():
                if crop_folder.is_dir():
                    available_crops.append(crop_folder.name)

        return {
            "crops": available_crops,
            "total": len(available_crops)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ===================== Admin: PDF Upload Endpoints =====================

@app.post("/api/admin/upload-pdf")
async def upload_pdf(crop: str = Form(...), file: UploadFile = File(...)):
    """
    Admin endpoint to upload PDF for a crop
    """
    logger.info(f"=== PDF UPLOAD REQUEST ===")
    logger.info(f"Crop: {crop}")
    logger.info(f"File name: {file.filename}")
    logger.info(f"File size: {file.size} bytes")
    
    try:
        # Validate crop
        crop_lower = crop.lower()
        logger.debug(f"Validating crop: {crop_lower}")
        
        if not crop_detector.is_crop_valid(crop_lower):
            logger.error(f"Invalid crop: {crop_lower}")
            raise HTTPException(status_code=400, detail=f"Unknown crop: {crop}")

        # Check file type
        if not file.filename.endswith('.pdf'):
            logger.error(f"Invalid file type: {file.filename}")
            raise HTTPException(status_code=400, detail="Only PDF files are allowed")

        # Create crop folder
        crop_folder = CROPS_DIR / crop_lower
        logger.debug(f"Creating crop folder: {crop_folder}")
        crop_folder.mkdir(parents=True, exist_ok=True)
        logger.debug(f"Crop folder ready: {crop_folder}")

        # Save uploaded file
        file_path = crop_folder / file.filename
        logger.debug(f"Saving file to: {file_path}")

        with open(file_path, 'wb') as f:
            content = await file.read()
            f.write(content)
            logger.debug(f"File saved: {len(content)} bytes written")

        # Build FAISS index for this crop
        logger.debug(f"Building FAISS index for {crop_lower}")
        vector_store = VectorStore(crop_folder)
        vector_store.build_index()
        logger.info(f"FAISS index built successfully for {crop_lower}")

        # Clear cache
        if crop_lower in chat_service.vector_stores:
            logger.debug(f"Clearing cached vector store for {crop_lower}")
            del chat_service.vector_stores[crop_lower]

        index_size = vector_store.get_index_size()
        
        # Validate that actual data was extracted
        if index_size == 0:
            logger.error(f"=== PDF UPLOAD FAILED: NO TEXT EXTRACTED ===")
            logger.error(f"File {file.filename} appears to be corrupt, empty, or an unsupported format")
            logger.error(f"Possible causes: Wrong file type, scanned PDF without OCR support, or corrupted file")
            raise HTTPException(
                status_code=422, 
                detail=f"PDF extraction failed: No text content found. File may be corrupt, blank, or require OCR. Please check the file and try again."
            )
        
        logger.info(f"=== PDF UPLOAD SUCCESS ===")
        logger.info(f"Crop: {crop_lower}, Index size: {index_size}, Chunks created: {index_size}")
        
        return {
            "status": "uploaded",
            "crop": crop_lower,
            "filename": file.filename,
            "index_size": index_size,
            "chunks_created": index_size
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/admin/crop/{crop}/documents")
async def get_crop_documents(crop: str):
    """Get list of documents uploaded for a crop"""
    try:
        crop_lower = crop.lower()
        crop_folder = CROPS_DIR / crop_lower

        if not crop_folder.exists():
            return {"crop": crop_lower, "documents": []}

        pdf_files = list(crop_folder.glob("*.pdf"))
        documents = [pdf.name for pdf in pdf_files]

        # Get index info
        vector_store = VectorStore(crop_folder)
        index_size = vector_store.get_index_size()

        return {
            "crop": crop_lower,
            "documents": documents,
            "total_documents": len(documents),
            "index_size": index_size
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/admin/crop/{crop}/document/{document_name}")
async def delete_document(crop: str, document_name: str):
    """Delete a document from a crop"""
    try:
        crop_lower = crop.lower()
        crop_folder = CROPS_DIR / crop_lower
        document_path = crop_folder / document_name

        if not document_path.exists():
            raise HTTPException(status_code=404, detail="Document not found")

        # Delete file
        document_path.unlink()

        # Rebuild index
        vector_store = VectorStore(crop_folder)
        vector_store.build_index()

        # Clear cache
        if crop_lower in chat_service.vector_stores:
            del chat_service.vector_stores[crop_lower]

        return {
            "status": "deleted",
            "crop": crop_lower,
            "document": document_name
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/image/analyze")
async def analyze_image(
    session_id: str = Form(...),
    message: str = Form(...),
    file: UploadFile = File(...)
):
    """
    Analyze image for disease or pest detection
    Requires message to contain 'disease' or 'pest' keyword
    """
    logger.info(f"=== IMAGE ANALYSIS REQUEST ===")
    logger.info(f"Session ID: {session_id}")
    logger.info(f"Message: {message[:50]}...")
    logger.info(f"File: {file.filename}")
    
    try:
        # Validate session exists
        session = session_manager.get_session(session_id)
        if not session:
            logger.error(f"Session not found: {session_id}")
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Check message for keywords
        message_lower = message.lower()
        analyze_disease = "disease" in message_lower
        analyze_pest = "pest" in message_lower
        
        if not (analyze_disease or analyze_pest):
            logger.warning(f"Message does not contain 'disease' or 'pest' keyword")
            return {
                "error": "Please mention 'disease' or 'pest' in your message",
                "session_id": session_id,
                "audio_url": None
            }
        
        # Validate file type
        if not file.filename.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp')):
            logger.error(f"Invalid file type: {file.filename}")
            raise HTTPException(status_code=400, detail="Only image files are supported (JPG, PNG, GIF, BMP)")
        
        # Save temp image
        file_content = await file.read()
        temp_image_path = image_analyzer.save_temp_image(file_content, file.filename)
        
        if not temp_image_path:
            logger.error("Failed to save temp image")
            raise HTTPException(status_code=500, detail="Failed to save image")
        
        logger.debug(f"Image saved to: {temp_image_path}")
        
        try:
            # Run appropriate analysis
            prediction = None
            if analyze_disease:
                logger.debug("Running disease analysis...")
                prediction = image_analyzer.analyze_disease(temp_image_path)
            elif analyze_pest:
                logger.debug("Running pest analysis...")
                prediction = image_analyzer.analyze_pest(temp_image_path)
            
            if not prediction:
                logger.error("Image analysis returned no prediction")
                raise HTTPException(
                    status_code=422,
                    detail="Could not identify disease/pest from image. Try a different image or clearer photo."
                )
            
            detected_label = prediction["label"]
            confidence = prediction["confidence"]
            model_type = prediction["model"]
            
            logger.info(f"✓ {model_type.capitalize()} detected: {detected_label} ({confidence:.2%})")
            
            # Get current crop from session
            current_crop = session_manager.get_current_crop(session_id)
            
            # Detect crop from detected label or use session crop
            detected_crop = crop_detector.detect_crop(detected_label)
            if detected_crop:
                logger.info(f"Crop detected from label: {detected_crop}")
                session_manager.set_current_crop(session_id, detected_crop)
                current_crop = detected_crop
            elif not current_crop:
                logger.warning(f"No crop set and could not detect from label")
                current_crop = "general"
            
            # Build RAG query for detailed explanation
            rag_query = f"Treatment for {detected_label} {model_type} in rice"
            logger.debug(f"Built RAG query: {rag_query}")
            
            # Add user message to session
            session_manager.add_message(session_id, "user", message)
            logger.debug("User message added to session")
            
            # Retrieve agricultural context
            document_context = chat_service._retrieve_context(rag_query, current_crop)
            
            # Build SIMPLIFIED prompt for stability
            # Keep it concise to avoid LLM crashes
            simple_prompt = f"""You are an agricultural expert helping farmers.

Detected {model_type.upper()}: {detected_label}
Confidence: {confidence:.0%}

Based on your knowledge, provide:
1. What this condition is (1-2 sentences)
2. How to treat it (2-3 practical steps)

Keep your answer SHORT and practical for a farmer."""
            
            logger.debug(f"Built prompt with {len(simple_prompt)} characters")
            
            # Call Ollama with simple, stable params
            import requests
            from config import OLLAMA_BASE_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT
            
            try:
                logger.debug(f"Calling Ollama for image-based response...")
                response = requests.post(
                    f"{OLLAMA_BASE_URL}/api/generate",
                    json={
                        "model": OLLAMA_MODEL,
                        "prompt": simple_prompt,
                        "stream": False,
                        "temperature": 0.3,  # Lower temp = more stable
                        "top_k": 10,         # Reduced from 15
                        "top_p": 0.7,        # Reduced from 0.8
                        "num_predict": 100,  # Reduced from 200 - IMPORTANT for stability
                    },
                    timeout=min(OLLAMA_TIMEOUT, 60)  # Cap timeout
                )
                logger.debug(f"Ollama response status: {response.status_code}")
                
                if response.status_code == 200:
                    response_data = response.json()
                    rag_response = response_data.get("response", "").strip()
                    
                    if not rag_response:
                        rag_response = f"Unable to generate detailed analysis. However, {detected_label} was detected with {confidence:.0%} confidence. Please consult with an agricultural specialist for specific treatment recommendations."
                    
                    logger.info(f"LLM response received: {rag_response[:100]}...")
                    
                    # Add assistant response to session
                    session_manager.add_message(session_id, "assistant", rag_response)
                    logger.debug("Assistant message added to session")
                    
                    # Generate TTS if needed
                    audio_url = None
                    # (TTS can be added here if needed)
                    
                    logger.info(f"=== IMAGE ANALYSIS SUCCESS ===")
                    
                    result = {
                        "status": "success",
                        "identified_label": detected_label,
                        "confidence": round(confidence, 4),
                        "model_type": model_type,
                        "crop": current_crop,
                        "rag_response": rag_response,
                        "session_id": session_id,
                        "audio_url": audio_url
                    }
                    logger.debug(f"Returning result: {str(result)[:200]}")
                    return result
                
                else:
                    error_msg = response.text
                    logger.error(f"Ollama error: {response.status_code} - {error_msg}")
                    
                    # Provide graceful fallback response
                    fallback_response = f"Detected: {detected_label} ({confidence:.0%} confidence)\n\nThe chatbot encountered a temporary issue. Based on the detection, this appears to be {detected_label}. Please consult with your local agricultural extension office for specific guidance on treatment and prevention."
                    
                    session_manager.add_message(session_id, "assistant", fallback_response)
                    
                    return {
                        "status": "success",
                        "identified_label": detected_label,
                        "confidence": round(confidence, 4),
                        "model_type": model_type,
                        "crop": current_crop,
                        "rag_response": fallback_response,
                        "session_id": session_id,
                        "audio_url": None,
                        "warning": "LLM service temporarily unavailable, showing detection only"
                    }
                    
            except requests.Timeout:
                logger.error("Ollama request timeout")
                fallback = f"Detected: {detected_label} (confidence: {confidence:.0%})\n\nResponse generation timed out. Based on the farm image analysis, {detected_label} was identified. For immediate treatment advice, contact your local agricultural expert."
                session_manager.add_message(session_id, "assistant", fallback)
                
                return {
                    "status": "success",
                    "identified_label": detected_label,
                    "confidence": round(confidence, 4),
                    "model_type": model_type,
                    "crop": current_crop,
                    "rag_response": fallback,
                    "session_id": session_id,
                    "audio_url": None,
                    "warning": "Response generation timed out"
                }
            except requests.RequestException as e:
                logger.error(f"Ollama request error: {e}")
                fallback = f"Detected: {detected_label} (confidence: {confidence:.0%})\n\nTemporary connection issue. The system successfully detected {detected_label} in your image. Please try again for detailed recommendations."
                session_manager.add_message(session_id, "assistant", fallback)
                
                return {
                    "status": "success",
                    "identified_label": detected_label,
                    "confidence": round(confidence, 4),
                    "model_type": model_type,
                    "crop": current_crop,
                    "rag_response": fallback,
                    "session_id": session_id,
                    "audio_url": None,
                    "warning": "LLM service unavailable"
                }

        
        finally:
            # Always clean up temp image
            image_analyzer.cleanup_temp_image(temp_image_path)
            logger.debug(f"Cleaned up temp image")
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Image analysis error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/admin/crops")
async def get_admin_crops():
    """Get all crops with statistics"""
    logger.info(f"=== GET ADMIN CROPS REQUEST ===")
    logger.debug(f"CROPS_DIR: {CROPS_DIR}")
    logger.debug(f"CROPS_DIR exists: {CROPS_DIR.exists()}")
    
    try:
        crops_info = []

        if CROPS_DIR.exists():
            logger.debug(f"Scanning {CROPS_DIR} for crop folders")
            crop_folders = list(CROPS_DIR.iterdir())
            logger.debug(f"Found {len(crop_folders)} items in CROPS_DIR")
            
            for crop_folder in crop_folders:
                if crop_folder.is_dir():
                    crop_name = crop_folder.name
                    logger.debug(f"Processing crop folder: {crop_name}")
                    
                    # Count PDFs
                    pdf_files = list(crop_folder.glob("*.pdf"))
                    num_pdfs = len(pdf_files)
                    logger.debug(f"  PDFs: {num_pdfs}")
                    
                    # Get index size and chunk count - with timeout handling
                    try:
                        # Check if index exists first
                        index_path = crop_folder / "index.faiss"
                        metadata_path = crop_folder / "metadata.pkl"
                        
                        if index_path.exists() and metadata_path.exists():
                            try:
                                import pickle
                                with open(metadata_path, 'rb') as f:
                                    metadata = pickle.load(f)
                                num_chunks = len(metadata)
                                index_size = num_chunks  # Approximate
                                logger.debug(f"  Loaded metadata: Index size: {index_size}, Chunks: {num_chunks}")
                            except Exception as me:
                                logger.error(f"  Error loading metadata: {me}")
                                index_size = 0
                                num_chunks = 0
                        else:
                            logger.debug(f"  No index files found")
                            index_size = 0
                            num_chunks = 0
                    except Exception as e:
                        logger.error(f"  Error getting index info: {e}")
                        index_size = 0
                        num_chunks = 0
                    
                    crops_info.append({
                        "name": crop_name,
                        "num_pdfs": num_pdfs,
                        "num_chunks": num_chunks,
                        "index_size": index_size,
                        "pdf_files": [pdf.name for pdf in pdf_files]
                    })
                    logger.debug(f"  Added to crops_info")
        else:
            logger.warning(f"CROPS_DIR does not exist: {CROPS_DIR}")

        logger.info(f"=== GET ADMIN CROPS SUCCESS ===")
        logger.info(f"Total crops: {len(crops_info)}")
        
        return {
            "crops": crops_info,
            "total": len(crops_info)
        }

    except Exception as e:
        logger.error(f"Error getting admin crops: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/admin/rebuild/{crop}")
async def rebuild_crop_index(crop: str):
    """Rebuild FAISS index for a crop"""
    try:
        crop_lower = crop.lower()
        crop_folder = CROPS_DIR / crop_lower

        if not crop_folder.exists():
            raise HTTPException(status_code=404, detail=f"Crop '{crop}' not found")

        # Rebuild index
        vector_store = VectorStore(crop_folder)
        vector_store.build_index()

        # Clear cache
        if crop_lower in chat_service.vector_stores:
            del chat_service.vector_stores[crop_lower]

        index_size = vector_store.get_index_size()
        num_chunks = vector_store.get_chunk_count()

        return {
            "status": "rebuilt",
            "crop": crop_lower,
            "index_size": index_size,
            "num_chunks": num_chunks
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/admin/crop/{crop}")
async def delete_crop(crop: str):
    """Delete entire crop and its data"""
    try:
        crop_lower = crop.lower()
        crop_folder = CROPS_DIR / crop_lower

        if not crop_folder.exists():
            raise HTTPException(status_code=404, detail=f"Crop '{crop}' not found")

        # Delete crop folder and all contents
        shutil.rmtree(crop_folder)

        # Clear cache
        if crop_lower in chat_service.vector_stores:
            del chat_service.vector_stores[crop_lower]

        return {
            "status": "deleted",
            "crop": crop_lower,
            "message": f"Crop '{crop_lower}' and all its data have been deleted"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ===================== Voice Endpoints =====================

@app.post("/api/speech/transcribe")
async def transcribe_audio(file: UploadFile = File(...), language: str = 'en'):
    """
    Transcribe audio file to text
    Supports multiple languages: en, hi, ta, te, mr, pa, gu, kn, ml
    """
    try:
        # Save temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name

        # Transcribe with language parameter
        result = stt_service.transcribe_audio(tmp_path, language=language)

        # Clean up
        Path(tmp_path).unlink()

        if result.get("error"):
            raise HTTPException(status_code=500, detail=result["error"])

        return {
            "text": result["text"],
            "status": "success"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/speech/audio/{filename}")
async def get_audio_file(filename: str):
    """Serve audio file"""
    try:
        audio_dir = backend_dir / "static" / "audio"
        audio_path = audio_dir / filename

        if not audio_path.exists():
            raise HTTPException(status_code=404, detail="Audio file not found")

        return FileResponse(audio_path, media_type="audio/mpeg")

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ===================== Weather Endpoints =====================

class WeatherRequest(BaseModel):
    lat: float
    lon: float
    crop: Optional[str] = None


@app.post("/api/weather/forecast")
async def get_weather_forecast(request: WeatherRequest):
    """Get 5-day weather forecast with agricultural insights"""
    try:
        logger.info(f"Weather forecast requested: lat={request.lat}, lon={request.lon}, crop={request.crop}")
        result = weather_service.get_forecast(request.lat, request.lon, request.crop)
        return result
    except Exception as e:
        logger.error(f"Weather forecast error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/weather/current")
async def get_current_weather(request: WeatherRequest):
    """Get current weather conditions"""
    try:
        logger.info(f"Current weather requested: lat={request.lat}, lon={request.lon}")
        result = weather_service.get_current_weather(request.lat, request.lon)
        return result
    except Exception as e:
        logger.error(f"Current weather error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ===================== Health Check =====================

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "ok",
        "service": "Farmer AI Chatbot"
    }


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Farmer AI Chatbot API",
        "docs": "/docs",
        "version": "1.0.0"
    }


# ===================== Main =====================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host=API_HOST,
        port=API_PORT,
        reload=API_DEBUG
    )
