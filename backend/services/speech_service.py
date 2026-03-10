import os
from pathlib import Path
import warnings
import subprocess
import json

warnings.filterwarnings("ignore")

# Try to import Faster-Whisper
try:
    from faster_whisper import WhisperModel
    WHISPER_AVAILABLE = True
    print("✓ Faster-Whisper loaded")
except ImportError:
    WHISPER_AVAILABLE = False
    print("⚠ Faster-Whisper not available, using fallback")

# Try to import speech_recognition
try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
    print("✓ Speech Recognition loaded")
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False
    print("⚠ Speech Recognition not available")


class SpeechToTextService:
    def __init__(self):
        self.whisper_available = WHISPER_AVAILABLE
        self.sr_available = SPEECH_RECOGNITION_AVAILABLE
        self.model = None
        
        if self.whisper_available:
            try:
                # Use CPU for stability (auto can be problematic)
                self.model = WhisperModel("base", device="cpu", compute_type="int8")
                print("✓ Whisper model loaded successfully")
            except Exception as e:
                print(f"✗ Error loading Whisper model: {e}")
                self.whisper_available = False
    
    def _convert_webm_to_wav(self, input_path: str, output_path: str) -> bool:
        """Convert WebM audio to WAV format using ffmpeg"""
        try:
            subprocess.run([
                'ffmpeg', '-i', input_path, 
                '-acodec', 'pcm_s16le',
                '-ar', '16000',
                output_path,
                '-y', '-loglevel', 'error'
            ], check=True, capture_output=True)
            return True
        except Exception as e:
            print(f"WebM conversion failed: {e}")
            return False

    def transcribe_audio(self, audio_file_path: str, language: str = "en") -> dict:
        """
        Transcribe audio file to text
        Tries multiple methods: Whisper → Google Speech Recognition
        Supports multiple languages (en, hi, ta, te, mr, pa, gu, kn, ml)
        """
        try:
            # Check if file exists
            if not os.path.exists(audio_file_path):
                return {
                    "error": "Audio file not found",
                    "text": None
                }

            # Method 1: Try Faster-Whisper (most reliable)
            if self.whisper_available and self.model:
                try:
                    print(f"[STT] Using Faster-Whisper for transcription (language: {language})...")
                    segments, info = self.model.transcribe(audio_file_path, language=language)
                    transcribed_text = " ".join([segment.text for segment in segments]).strip()
                    
                    if transcribed_text:
                        print(f"[STT] ✓ Whisper transcription success: {transcribed_text[:50]}...")
                        return {
                            "text": transcribed_text,
                            "error": None
                        }
                except Exception as e:
                    print(f"[STT] Whisper failed: {e}")

            # Method 2: Try speech_recognition library
            if self.sr_available:
                try:
                    print(f"[STT] Using Google Speech Recognition (fallback, language: {language})...")
                    recognizer = sr.Recognizer()
                    
                    # Convert WebM to WAV if needed
                    wav_path = audio_file_path
                    if audio_file_path.endswith('.webm'):
                        wav_path = audio_file_path.replace('.webm', '_converted.wav')
                        if not self._convert_webm_to_wav(audio_file_path, wav_path):
                            wav_path = audio_file_path
                    
                    with sr.AudioFile(wav_path) as source:
                        audio = recognizer.record(source)
                    
                    # Map language codes to Google Speech Recognition format
                    lang_map = {
                        'en': 'en-US',
                        'hi': 'hi-IN',
                        'ta': 'ta-IN',
                        'te': 'te-IN',
                        'mr': 'mr-IN',
                        'pa': 'pa-IN',
                        'gu': 'gu-IN',
                        'kn': 'kn-IN',
                        'ml': 'ml-IN',
                    }
                    google_lang = lang_map.get(language, 'en-US')
                    
                    # Try Google Speech Recognition
                    text = recognizer.recognize_google(audio, language=google_lang)
                    print(f"[STT] ✓ Google Speech Recognition success: {text[:50]}...")
                    
                    # Clean up converted file
                    if wav_path != audio_file_path and os.path.exists(wav_path):
                        os.remove(wav_path)
                    
                    return {
                        "text": text,
                        "error": None
                    }
                except sr.UnknownValueError:
                    return {
                        "error": "Could not understand audio. Please speak clearly.",
                        "text": None
                    }
                except sr.RequestError as e:
                    print(f"[STT] Google API error: {e}")
                except Exception as e:
                    print(f"[STT] Speech Recognition failed: {e}")

            # If all methods fail
            return {
                "error": "Speech recognition is not available. Please ensure Faster-Whisper or speech_recognition is installed.",
                "text": None
            }

        except Exception as e:
            print(f"[STT] Unexpected error: {e}")
            return {
                "error": f"Transcription error: {str(e)}",
                "text": None
            }


# Global service instance
print("[STT] Initializing Speech-to-Text service...")
stt_service = SpeechToTextService()
print(f"[STT] Service initialized - Whisper: {stt_service.whisper_available}, SR: {stt_service.sr_available}")

