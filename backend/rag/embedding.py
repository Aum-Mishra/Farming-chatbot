from typing import List
import numpy as np
from sentence_transformers import SentenceTransformer
import torch

# Global model instance (loaded once at startup)
_embedding_model_instance = None

def get_embedding_model(model_name: str = "all-MiniLM-L6-v2"):
    """Get global embedding model instance (cached)"""
    global _embedding_model_instance
    if _embedding_model_instance is None:
        _embedding_model_instance = EmbeddingModel(model_name)
    return _embedding_model_instance


class EmbeddingModel:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """Initialize embedding model with GPU support"""
        # Use GPU if available, otherwise CPU
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Using device for embeddings: {self.device}")
        
        self.model = SentenceTransformer(model_name, device=self.device)
        # Enable inference mode for better performance
        self.model.eval()
        # Enable mixed precision for faster computation
        try:
            self.model.half()
            print("Mixed precision (FP16) enabled for faster embeddings")
        except:
            pass

    def embed_text(self, text: str) -> List[float]:
        """Embed single text"""
        with torch.no_grad():
            embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding.tolist()

    def embed_texts(self, texts: List[str], batch_size: int = 64) -> List[List[float]]:
        """Embed multiple texts with batch processing"""
        with torch.no_grad():
            embeddings = self.model.encode(
                texts,
                convert_to_numpy=True,
                batch_size=batch_size,  # Larger batches for efficiency
                show_progress_bar=True
            )
        return embeddings.tolist()

    def get_embedding_dimension(self) -> int:
        """Get embedding dimension"""
        return self.model.get_sentence_embedding_dimension()

