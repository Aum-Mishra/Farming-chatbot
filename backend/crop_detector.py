from typing import Optional
from config import KNOWN_CROPS


class CropDetector:
    def __init__(self):
        self.crops = [crop.lower() for crop in KNOWN_CROPS]

    def detect_crop(self, text: str) -> Optional[str]:
        """
        Detect crop name in text
        Returns crop name or None if not found
        """
        text_lower = text.lower()

        # Check for exact matches and partial matches
        for crop in self.crops:
            if crop in text_lower:
                return crop

        return None

    def is_crop_valid(self, crop: str) -> bool:
        """Check if crop name is valid"""
        return crop.lower() in self.crops

    def get_known_crops(self) -> list:
        """Return list of known crops"""
        return self.crops


# Global crop detector instance
crop_detector = CropDetector()
