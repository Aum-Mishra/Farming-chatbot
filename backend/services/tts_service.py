import os
from pathlib import Path
from datetime import datetime
import warnings

warnings.filterwarnings("ignore")

try:
    from gtts import gTTS, gTTSError
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False
    gTTSError = Exception  # Fallback
    print("Warning: gTTS not installed. Text-to-speech will be disabled.")


class TextToSpeechService:
    def __init__(self, audio_dir: str = None):
        self.available = GTTS_AVAILABLE
        from config import AUDIO_DIR
        self.audio_dir = Path(audio_dir) if audio_dir else AUDIO_DIR
        self.audio_dir.mkdir(parents=True, exist_ok=True)

    def text_to_speech(self, text: str, language: str = "en") -> dict:
        """
        Convert text to speech and save as MP3
        Returns path to audio file or error
        Optimized for gTTS 2.3.2
        """
        if not self.available:
            return {
                "error": "gTTS is not available",
                "audio_url": None,
                "audio_file": None
            }

        try:
            # Limit text length for gTTS
            if len(text) > 2000:
                text = text[:2000] + "..."

            # Clean text of special characters that might cause issues
            text = text.encode('utf-8', errors='ignore').decode('utf-8')

            # Create unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            filename = f"response_{timestamp}.mp3"
            filepath = self.audio_dir / filename

            # Generate speech with improved error handling
            try:
                tts = gTTS(text=text, lang=language, slow=False)
                tts.save(str(filepath))
            except gTTSError as gtts_err:
                # Try with slower speed if normal speed fails
                print(f"gTTS error, retrying with slower speed: {gtts_err}")
                tts = gTTS(text=text, lang=language, slow=True)
                tts.save(str(filepath))

            # Return relative URL
            audio_url = f"/static/audio/{filename}"

            return {
                "audio_url": audio_url,
                "audio_file": filename,
                "error": None
            }

        except Exception as e:
            return {
                "error": f"TTS error: {str(e)}",
                "audio_url": None,
                "audio_file": None
            }

    def cleanup_old_files(self, max_age_hours: int = 24):
        """Clean up audio files older than max_age_hours"""
        import time
        try:
            now = time.time()
            for file in self.audio_dir.glob("*.mp3"):
                if os.stat(file).st_mtime < now - (max_age_hours * 3600):
                    os.remove(file)
                    print(f"Cleaned up old audio file: {file}")
        except Exception as e:
            print(f"Error cleaning up audio files: {e}")


# Global service instance
tts_service = TextToSpeechService()
