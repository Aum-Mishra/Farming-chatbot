from typing import List, Tuple
from config import CHUNK_SIZE, CHUNK_OVERLAP
import logging

logger = logging.getLogger(__name__)


class TextChunker:
    def __init__(self, chunk_size: int = CHUNK_SIZE, chunk_overlap: int = CHUNK_OVERLAP):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_text(self, text: str, source: str = "unknown") -> List[dict]:
        """
        Chunk text into overlapping chunks
        Returns list of dicts with text and metadata
        """
        chunks = []

        # Split by newlines first
        paragraphs = text.split('\n')
        current_chunk = ""

        for paragraph in paragraphs:
            # Clean paragraph
            paragraph = paragraph.strip()

            if not paragraph:
                continue

            # If adding paragraph exceeds size, save current chunk and start new one
            if len(current_chunk) + len(paragraph) + 1 > self.chunk_size:
                if current_chunk:
                    chunks.append({
                        "text": current_chunk.strip(),
                        "source": source
                    })

                # Keep overlap
                words = current_chunk.split()
                overlap_words = words[-int(len(words) * 0.2):] if len(words) > 5 else words
                current_chunk = " ".join(overlap_words) + " " + paragraph
            else:
                current_chunk += paragraph + " "

        # Add last chunk
        if current_chunk:
            chunks.append({
                "text": current_chunk.strip(),
                "source": source
            })

        logger.debug(f"Chunked '{source}': {len(chunks)} chunks (chunk_size={self.chunk_size})")
        return chunks

    def chunk_documents(self, documents: List[Tuple[str, str]]) -> List[dict]:
        """
        Chunk multiple documents
        documents: List of (filename, text) tuples
        Returns list of chunks with metadata
        """
        all_chunks = []

        for filename, text in documents:
            logger.debug(f"Chunking {filename} ({len(text)} chars)...")
            chunks = self.chunk_text(text, source=filename)
            all_chunks.extend(chunks)
            logger.debug(f"  Created {len(chunks)} chunks from {filename}")

        logger.info(f"Total chunks from all documents: {len(all_chunks)}")
        return all_chunks
