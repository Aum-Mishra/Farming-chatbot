import requests
from typing import Optional, List, Dict, Any
from config import OLLAMA_BASE_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT, TOP_K_RETRIEVAL, LLM_TEMPERATURE, MAX_CONTEXT_WORDS
from pathlib import Path
import sys
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - [%(levelname)s] - %(message)s'
)
logger = logging.getLogger(__name__)

sys.path.insert(0, str(Path(__file__).parent.parent / "rag"))

try:
    # Try importing as if rag is in sys.path (when called from main.py)
    from embedding import EmbeddingModel, get_embedding_model
    from chunking import TextChunker
    from pdf_loader import PDFLoader
    from vector_store import VectorStore
except ImportError:
    # Fallback to relative imports (when rag is a package)
    from .embedding import EmbeddingModel, get_embedding_model
    from .chunking import TextChunker
    from .pdf_loader import PDFLoader
    from .vector_store import VectorStore

from session_manager import session_manager
from crop_detector import crop_detector

try:
    # Try importing from services module (when called from main.py)
    from scheme_service import scheme_service
    from price_service import price_service
except ImportError:
    # Fallback to relative imports (when services is a package)
    from .scheme_service import scheme_service
    from .price_service import price_service


class ChatService:
    def __init__(self):
        self.ollama_url = OLLAMA_BASE_URL
        self.model = OLLAMA_MODEL
        self.vector_stores = {}  # Cache for vector stores by crop
        logger.info(f"ChatService initialized with Ollama URL: {self.ollama_url}, Model: {self.model}")

    def _load_vector_store(self, crop: str) -> Optional[VectorStore]:
        """Load or create vector store for crop"""
        logger.debug(f"Loading vector store for crop: {crop}")
        
        if crop in self.vector_stores:
            logger.debug(f"Vector store for {crop} already cached")
            return self.vector_stores[crop]

        try:
            from config import CROPS_DIR
            crop_folder = CROPS_DIR / crop.lower()

            if not crop_folder.exists():
                logger.warning(f"Crop folder does not exist: {crop_folder}")
                crop_folder.mkdir(parents=True, exist_ok=True)

            logger.debug(f"Created/found crop folder: {crop_folder}")
            vector_store = VectorStore(crop_folder)
            self.vector_stores[crop] = vector_store
            logger.debug(f"Vector store loaded successfully for {crop}")
            return vector_store
        except Exception as e:
            logger.error(f"Error loading vector store for {crop}: {e}", exc_info=True)
            return None

    def _get_system_prompt(self) -> str:
        """Get system prompt"""
        try:
            from config import PROMPTS_DIR
            prompt_file = PROMPTS_DIR / "system_prompt.txt"
            if prompt_file.exists():
                with open(prompt_file, 'r') as f:
                    prompt = f.read()
                    logger.debug(f"Loaded system prompt from file")
                    return prompt
        except Exception as e:
            logger.warning(f"Could not load system prompt from file: {e}")

        default_prompt = """You are an agricultural advisor helping farmers with crop-specific information.
- Give practical, simple advice in the farmer's language.
- Use real measurements (bags, kg, liters).
- Base your answers only on provided information.
- If you don't know, say you don't know instead of guessing.
- Be friendly and encouraging."""
        logger.debug(f"Using default system prompt")
        return default_prompt

    def _retrieve_context(self, query: str, crop: str, top_k: int = TOP_K_RETRIEVAL) -> str:
        """Retrieve relevant context from crop documents (optimized)"""
        logger.debug(f"Retrieving context for query: {query[:50]}... from crop: {crop}")
        
        vector_store = self._load_vector_store(crop)

        if vector_store is None:
            logger.warning(f"Vector store is None for {crop}")
            return ""

        if vector_store.is_empty():
            logger.warning(f"Vector store is empty for {crop}")
            return ""

        logger.debug(f"Vector store has {vector_store.index.ntotal if hasattr(vector_store, 'index') and vector_store.index else 0} vectors")

        # Search for relevant chunks (reduced top_k for faster retrieval)
        try:
            results = vector_store.search(query, top_k=top_k)
            logger.debug(f"Retrieved {len(results) if results else 0} chunks from vector store")
        except Exception as e:
            logger.error(f"Error searching vector store: {e}", exc_info=True)
            return ""

        if not results:
            logger.warning(f"No results found for query: {query[:50]}...")
            return ""

        # Format context with word limit
        context_parts = []
        word_count = 0
        for i, (chunk_text, distance) in enumerate(results, 1):
            chunk_words = len(chunk_text.split())
            if word_count + chunk_words > MAX_CONTEXT_WORDS:
                logger.debug(f"Reached max context word limit ({word_count}/{MAX_CONTEXT_WORDS})")
                break
            context_parts.append(f"[{i}] {chunk_text}")
            word_count += chunk_words

        if not context_parts:
            logger.warning(f"No context parts remaining after word limit")
            return ""

        context = "Relevant information:\n" + "\n".join(context_parts) + "\n"
        logger.debug(f"Built context with {len(context_parts)} chunks, {word_count} words")
        return context

    def _build_prompt(self, session_id: str, query: str, crop: str) -> str:
        """Build prompt for Ollama"""
        logger.debug(f"Building prompt for session: {session_id}, crop: {crop}")
        
        system_prompt = self._get_system_prompt()

        # Get conversation context
        session = session_manager.get_session(session_id)
        conversation_context = ""
        if session:
            conversation_context = session.get_context()
            logger.debug(f"Built conversation context: {len(conversation_context)} chars")

        # Retrieve relevant documents
        document_context = self._retrieve_context(query, crop)
        
        if not document_context:
            logger.warning(f"No document context retrieved for crop: {crop}")

        # Build final prompt
        prompt = f"""{system_prompt}

## Conversation History:
{conversation_context}

## Relevant Documents:
{document_context}

## Farmer's Question:
{query}

## Your Response:"""

        logger.debug(f"Final prompt built, total length: {len(prompt)} chars")
        return prompt

    def _handle_scheme_query(self, session_id: str, query: str) -> Optional[Dict[str, Any]]:
        """Handle government scheme queries"""
        logger.info(f"[INTENT ROUTER] Scheme query detected")
        
        try:
            scheme_result = scheme_service.get_schemes(query)
            
            if scheme_result['status'] == 'no_match':
                # Ask for clarification
                logger.debug(f"No schemes matched, asking for clarification")
                
                response = f"""I couldn't find a matching scheme for your query.

Could you provide more details such as:
- Which crop are you growing?
- What is your state?
- What type of farmer are you (small, marginal, large)?
- What kind of scheme are you looking for (loan, subsidy, insurance)?

This will help me find the best scheme for you!"""
                
                session_manager.add_message(session_id, "user", query)
                session_manager.add_message(session_id, "assistant", response)
                
                return {
                    "response": response,
                    "session_id": session_id,
                    "crop": None,
                    "audio_url": None,
                    "type": "scheme"
                }
            
            elif scheme_result['status'] == 'success':
                # Format schemes
                schemes_text = []
                for i, scheme in enumerate(scheme_result['schemes'], 1):
                    schemes_text.append(scheme_service.format_scheme_response(scheme))
                
                response = f"""🎯 **Government Schemes Available For You**

Based on your query, here are the most relevant schemes:

{chr(10).join(['---' + chr(10) + st for st in schemes_text])}

---

Would you like more information about any of these schemes? Or would you like to know about other schemes?"""
                
                session_manager.add_message(session_id, "user", query)
                session_manager.add_message(session_id, "assistant", response)
                
                logger.info(f"[INTENT ROUTER] Returned {len(scheme_result['schemes'])} schemes")
                return {
                    "response": response,
                    "session_id": session_id,
                    "crop": None,
                    "audio_url": None,
                    "type": "scheme"
                }
        
        except Exception as e:
            logger.error(f"Error in scheme handler: {e}", exc_info=True)
        
        return None

    def _handle_price_query(self, session_id: str, query: str) -> Optional[Dict[str, Any]]:
        """Handle mandi price queries"""
        logger.info(f"[INTENT ROUTER] Price query detected")
        
        try:
            price_result = price_service.get_prices(query)
            
            if price_result['status'] == 'error':
                return None  # Fall back to RAG
            
            elif price_result['status'] == 'no_crop':
                logger.debug(f"Crop not identified in price query")
                
                available = price_service.get_available_crops()
                crops_list = ", ".join(available[:5]) if available else "various crops"
                
                response = f"""I need to know which crop's price you want to check.

Some available crops: {crops_list}

Please ask like: "What is the price of wheat?" or "Mandi rate of rice in Punjab?"

Which crop's price would you like to know?"""
                
                session_manager.add_message(session_id, "user", query)
                session_manager.add_message(session_id, "assistant", response)
                
                return {
                    "response": response,
                    "session_id": session_id,
                    "crop": None,
                    "audio_url": None,
                    "type": "price"
                }
            
            elif price_result['status'] == 'no_match':
                logger.debug(f"No price data matched")
                
                response = f"""Sorry, I don't have current price data for that crop right now.

{price_result['next_step']}

Try asking about: Rice, Wheat, Maize, Cotton, Sugarcane, Onion, or Potato."""
                
                session_manager.add_message(session_id, "user", query)
                session_manager.add_message(session_id, "assistant", response)
                
                return {
                    "response": response,
                    "session_id": session_id,
                    "crop": None,
                    "audio_url": None,
                    "type": "price"
                }
            
            elif price_result['status'] == 'state_not_available':
                logger.debug(f"State not available for crop")
                
                response = f"""{price_result['message']}

{price_result['next_step']}"""
                
                session_manager.add_message(session_id, "user", query)
                session_manager.add_message(session_id, "assistant", response)
                
                return {
                    "response": response,
                    "session_id": session_id,
                    "crop": None,
                    "audio_url": None,
                    "type": "price"
                }
            
            elif price_result['status'] == 'success':
                # Format prices
                prices_text = []
                for price in price_result['prices']:
                    prices_text.append(price_service.format_price_response(price))
                
                # Add note if state was not available
                state_note = ""
                if price_result.get('state_warning'):
                    state_note = f"\n⚠️ **Note:** We don't have data for {price_result['query_context']['state'].split(' (')[0]}, but here are prices from nearby states.\n"
                
                response = f"""📊 **Today's Mandi Prices - {price_result['query_context']['crop']}**
{state_note}
{chr(10).join(['---' + chr(10) + pt for pt in prices_text])}

---

**💡 Tip:** Prices vary by market and season. Check with your local mandi for the most accurate rates.

Would you like prices for another crop?"""
                
                session_manager.add_message(session_id, "user", query)
                session_manager.add_message(session_id, "assistant", response)
                
                logger.info(f"[INTENT ROUTER] Returned prices for {len(price_result['prices'])} markets")
                return {
                    "response": response,
                    "session_id": session_id,
                    "crop": price_result['query_context']['crop'],
                    "audio_url": None,
                    "type": "price"
                }
        
        except Exception as e:
            logger.error(f"Error in price handler: {e}", exc_info=True)
        
        return None

    def _route_intent(self, session_id: str, query: str) -> Optional[Dict[str, Any]]:
        """Route query to appropriate handler (scheme, price, or RAG)"""
        logger.debug(f"[INTENT ROUTER] Analyzing query intent...")
        
        # Check for scheme intent
        if scheme_service.detect_scheme_intent(query):
            logger.info(f"[INTENT ROUTER] Scheme intent detected")
            result = self._handle_scheme_query(session_id, query)
            if result:
                return result
        
        # Check for price intent
        if price_service.detect_price_intent(query):
            logger.info(f"[INTENT ROUTER] Price intent detected")
            result = self._handle_price_query(session_id, query)
            if result:
                return result
        
        # No specific intent, use normal RAG
        logger.debug(f"[INTENT ROUTER] No specific intent, using RAG")
        return None

    def chat(self, session_id: str, message: str) -> dict:
        """
        Process chat message and generate response
        """
        logger.info(f"=== CHAT REQUEST ===")
        logger.info(f"Session ID: {session_id}")
        logger.info(f"Message: {message[:50]}...")
        
        # Get session
        session = session_manager.get_session(session_id)
        if not session:
            logger.error(f"Session not found: {session_id}")
            return {
                "error": "Session not found",
                "session_id": session_id
            }

        logger.debug(f"Session retrieved successfully")

        # ============ INTENT ROUTING ============
        # Route to specialized handlers (scheme, price) or normal RAG
        intent_result = self._route_intent(session_id, message)
        if intent_result:
            logger.info(f"=== INTENT ROUTED RESPONSE ===")
            return intent_result
        
        # ============ NORMAL RAG FLOW ============
        logger.debug(f"Using normal RAG flow")

        # Detect crop
        detected_crop = crop_detector.detect_crop(message)
        if detected_crop:
            logger.info(f"CROP DETECTED: {detected_crop}")
            session_manager.set_current_crop(session_id, detected_crop)
        else:
            logger.debug(f"No crop detected in message")

        # Get current crop
        current_crop = session_manager.get_current_crop(session_id)
        logger.info(f"Current crop set to: {current_crop}")

        if not current_crop:
            logger.warning(f"No crop selected for session {session_id}")
            return {
                "response": "Please tell me which crop you are asking about. I know about: wheat, rice, corn, cotton, sugarcane, potato, tomato, onion, and many others.",
                "session_id": session_id,
                "crop": None,
                "audio_url": None
            }

        # Add user message to session
        session_manager.add_message(session_id, "user", message)
        logger.debug(f"User message added to session")

        # Build prompt
        logger.debug(f"Building prompt...")
        prompt = self._build_prompt(session_id, message, current_crop)
        logger.debug(f"Prompt built successfully")

        # Call Ollama with optimized settings for speed
        try:
            logger.debug(f"Calling Ollama at {self.ollama_url}/api/generate")
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "temperature": LLM_TEMPERATURE,  # Lower temp = faster + more consistent
                    "top_k": 15,  # Reduced for faster generation
                    "top_p": 0.8,  # Reduced for faster generation
                    "num_predict": 100,  # Keep responses SHORT for faster generation
                },
                timeout=OLLAMA_TIMEOUT
            )
            logger.debug(f"Ollama response status: {response.status_code}")

            if response.status_code == 200:
                response_data = response.json()
                assistant_response = response_data.get("response", "").strip()
                logger.info(f"LLM Response received: {assistant_response[:100]}...")

                # Add assistant response to session
                session_manager.add_message(session_id, "assistant", assistant_response)
                logger.debug(f"Assistant message added to session")

                result = {
                    "response": assistant_response,
                    "session_id": session_id,
                    "crop": current_crop,
                    "audio_url": None
                }
                logger.info(f"=== CHAT RESPONSE SUCCESS ===")
                return result
            else:
                error_msg = f"Ollama error: {response.status_code} - {response.text}"
                logger.error(error_msg)
                return {
                    "error": "Failed to generate response. Please try again.",
                    "session_id": session_id
                }

        except requests.exceptions.Timeout:
            logger.error(f"Ollama request timed out after {LLM_TIMEOUT} seconds")
            return {
                "error": "Response generation timed out. Please try again.",
                "session_id": session_id
            }
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Cannot connect to Ollama at {self.ollama_url}: {e}")
            return {
                "error": f"Cannot connect to Ollama. Make sure it's running on {self.ollama_url}",
                "session_id": session_id
            }
        except Exception as e:
            logger.error(f"Chat error: {e}", exc_info=True)
            return {
                "error": f"Error generating response: {str(e)}",
                "session_id": session_id
            }

    def get_session_messages(self, session_id: str) -> dict:
        """Get all messages from session"""
        logger.debug(f"Getting messages for session: {session_id}")
        
        session = session_manager.get_session(session_id)
        if not session:
            logger.error(f"Session not found: {session_id}")
            return {"error": "Session not found"}

        messages = session.get_messages()
        logger.debug(f"Retrieved {len(messages)} messages from session")
        
        return {
            "session_id": session_id,
            "messages": messages,
            "current_crop": session.current_crop
        }


# Global chat service instance
chat_service = ChatService()
logger.info("Global ChatService instance created")
