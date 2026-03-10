"""
Translation Service for Multi-Language Support
Translates between user language and English for LLM processing
"""
import warnings
warnings.filterwarnings("ignore")

# Supported languages
SUPPORTED_LANGUAGES = {
    "en": {"name": "English", "native": "English"},
    "hi": {"name": "Hindi", "native": "हिंदी"},
    "ta": {"name": "Tamil", "native": "தமிழ்"},
    "te": {"name": "Telugu", "native": "తెలుగు"},
    "mr": {"name": "Marathi", "native": "मराठी"},
    "pa": {"name": "Punjabi", "native": "ਪੰਜਾਬੀ"},
    "gu": {"name": "Gujarati", "native": "ગુજરાતી"},
    "kn": {"name": "Kannada", "native": "ಕನ್ನಡ"},
    "ml": {"name": "Malayalam", "native": "മലയാളം"},
}

try:
    from deep_translator import GoogleTranslator
    TRANSLATION_AVAILABLE = True
    print("✓ Google Translate (deep-translator) loaded")
except ImportError:
    TRANSLATION_AVAILABLE = False
    print("⚠ Google Translate not available - installing required")


class TranslationService:
    def __init__(self):
        self.available = TRANSLATION_AVAILABLE
        self.translators = {}
        
        if self.available:
            try:
                # Pre-create translator instances for common language pairs
                self.default_translator = GoogleTranslator(source='auto', target='en')
                print("✓ Translation service initialized (deep-translator)")
            except Exception as e:
                print(f"✗ Error initializing translator: {e}")
                self.available = False
    
    def translate(self, text: str, source_lang: str = "en", target_lang: str = "en") -> dict:
        """
        Translate text from source language to target language
        
        Args:
            text: Text to translate
            source_lang: Source language code (e.g., 'hi', 'ta')
            target_lang: Target language code (e.g., 'en')
        
        Returns:
            {
                "translated_text": "...",
                "original_text": "...",
                "source_lang": "hi",
                "target_lang": "en",
                "error": None
            }
        """
        if not self.available:
            return {
                "error": "Translation service not available",
                "translated_text": text,
                "original_text": text,
                "source_lang": source_lang,
                "target_lang": target_lang
            }
        
        # Skip translation if source and target are same
        if source_lang == target_lang:
            return {
                "translated_text": text,
                "original_text": text,
                "source_lang": source_lang,
                "target_lang": target_lang,
                "error": None
            }
        
        try:
            # Validate languages
            if source_lang not in SUPPORTED_LANGUAGES and source_lang != "auto":
                return {
                    "error": f"Unsupported source language: {source_lang}",
                    "translated_text": text,
                    "original_text": text,
                    "source_lang": source_lang,
                    "target_lang": target_lang
                }
            
            if target_lang not in SUPPORTED_LANGUAGES:
                return {
                    "error": f"Unsupported target language: {target_lang}",
                    "translated_text": text,
                    "original_text": text,
                    "source_lang": source_lang,
                    "target_lang": target_lang
                }
            
            # Translate using deep-translator
            translator = GoogleTranslator(source=source_lang if source_lang != "auto" else "auto", target=target_lang)
            translated = translator.translate(text)
            
            return {
                "translated_text": translated if translated else text,
                "original_text": text,
                "source_lang": source_lang,
                "target_lang": target_lang,
                "error": None
            }
            
        except Exception as e:
            print(f"[Translation] Error translating {source_lang}→{target_lang}: {e}")
            return {
                "error": f"Translation failed: {str(e)}",
                "translated_text": text,
                "original_text": text,
                "source_lang": source_lang,
                "target_lang": target_lang
            }
    
    def get_supported_languages(self) -> dict:
        """Get list of supported languages"""
        return SUPPORTED_LANGUAGES
    
    def detect_language(self, text: str) -> dict:
        """
        Detect the language of input text
        
        Returns:
            {
                "detected_language": "hi",
                "confidence": 0.95,
                "error": None
            }
        """
        if not self.available:
            return {
                "error": "Translation service not available",
                "detected_language": "en",
                "confidence": 0.0
            }
        
        try:
            # google_trans_new detect_language returns (lang_code, confidence)
            result = self.translator.detect(text)
            lang_code = result[0] if result else "en"
            
            return {
                "detected_language": lang_code,
                "confidence": 0.95,  # Approximate confidence
                "error": None
            }
        except Exception as e:
            print(f"[Translation] Error detecting language: {e}")
            return {
                "error": f"Detection failed: {str(e)}",
                "detected_language": "en",
                "confidence": 0.0
            }


# Global service instance
translation_service = TranslationService()

# Logging
print("[Translation] Service initialized - Supported languages: 9 Indian languages + English")
