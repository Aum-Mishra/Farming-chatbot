import os
import pickle
from typing import List, Tuple, Optional
from pathlib import Path
import numpy as np
import faiss
import torch
import logging

logger = logging.getLogger(__name__)

# These modules are in the same rag package or backend
try:
    # Try importing as if rag is in sys.path (when called from main.py)
    from embedding import EmbeddingModel, get_embedding_model
    from chunking import TextChunker
    from pdf_loader import PDFLoader
except ImportError:
    # Fallback to relative imports (when rag is a package)
    from .embedding import EmbeddingModel, get_embedding_model
    from .chunking import TextChunker
    from .pdf_loader import PDFLoader


class VectorStore:
    def __init__(self, crop_folder: Path):
        self.crop_folder = crop_folder
        self.index_path = crop_folder / "index.faiss"
        self.metadata_path = crop_folder / "metadata.pkl"

        # Use cached global embedding model (loaded once at startup)
        self.embedding_model = get_embedding_model()
        self.index: Optional[faiss.IndexHNSWFlat] = None
        self.metadata = []

        # Load existing index if available
        self._load_index()

    def _create_index(self, dimension: int):
        """Create FAISS index with HNSW for faster search"""
        try:
            # Use HNSW index for ~10x faster search on mid-size datasets
            self.index = faiss.IndexHNSWFlat(dimension, 16)  # M=16 for good balance
            self.index.hnsw.efConstruction = 200
            print(f"Created HNSW FAISS index (dimension={dimension})")
        except Exception as e:
            print(f"Could not create HNSW index: {e}")
            print("Falling back to FlatL2 index")
            # Fallback to FlatL2 if HNSW not available
            self.index = faiss.IndexFlatL2(dimension)

    def _save_index(self):
        """Save FAISS index and metadata"""
        if self.index is not None:
            try:
                # Save index directly (CPU-only for faiss-cpu)
                faiss.write_index(self.index, str(self.index_path))
            except Exception as e:
                print(f"Error saving FAISS index: {e}")
                raise

        with open(self.metadata_path, 'wb') as f:
            pickle.dump(self.metadata, f)

    def _load_index(self):
        """Load existing FAISS index and metadata"""
        if self.index_path.exists() and self.metadata_path.exists():
            try:
                self.index = faiss.read_index(str(self.index_path))
                with open(self.metadata_path, 'rb') as f:
                    self.metadata = pickle.load(f)
                print(f"Loaded existing index with {self.index.ntotal} vectors")
            except Exception as e:
                print(f"Error loading index: {e}")
                self.index = None
                self.metadata = []

    def build_index(self):
        """Build FAISS index from PDFs in crop folder"""
        # Load PDFs
        pdf_loader = PDFLoader(self.crop_folder)
        documents = pdf_loader.load_pdfs()

        if not documents:
            print(f"No PDFs found in {self.crop_folder}")
            return

        # Chunk documents
        chunker = TextChunker()
        chunks = chunker.chunk_documents(documents)

        if not chunks:
            print("No chunks created")
            return

        # Extract chunk texts
        chunk_texts = [chunk["text"] for chunk in chunks]

        # Create embeddings
        print(f"Creating embeddings for {len(chunk_texts)} chunks...")
        embeddings = self.embedding_model.embed_texts(chunk_texts)
        embeddings_array = np.array(embeddings, dtype=np.float32)

        # Create FAISS index
        dimension = embeddings_array.shape[1]
        self._create_index(dimension)

        # Add embeddings to index
        self.index.add(embeddings_array)

        # Store metadata
        self.metadata = chunks

        # Save index
        self._save_index()

        print(f"Index built successfully with {len(chunks)} chunks")

    def search(self, query: str, top_k: int = 3) -> List[Tuple[str, float]]:
        """
        Search for similar chunks
        Returns list of (chunk_text, distance) tuples
        """
        if self.index is None or not self.metadata:
            return []

        try:
            # Embed query
            query_embedding = self.embedding_model.embed_text(query)
            query_array = np.array([query_embedding], dtype=np.float32)

            # Search
            distances, indices = self.index.search(query_array, min(top_k, len(self.metadata)))

            # Get results
            results = []
            for idx, distance in zip(indices[0], distances[0]):
                if idx < len(self.metadata):
                    chunk = self.metadata[int(idx)]
                    results.append((chunk["text"], float(distance)))

            return results
        except Exception as e:
            print(f"Error during search: {e}")
            return []

    def add_document(self, document_text: str, source: str):
        """Add new document to index"""
        try:
            # Chunk document
            chunker = TextChunker()
            chunks = chunker.chunk_text(document_text, source=source)

            if not chunks:
                return

            # Embed chunks
            chunk_texts = [chunk["text"] for chunk in chunks]
            embeddings = self.embedding_model.embed_texts(chunk_texts)
            embeddings_array = np.array(embeddings, dtype=np.float32)

            # Initialize index if needed
            if self.index is None:
                dimension = embeddings_array.shape[1]
                self._create_index(dimension)

            # Add to index
            self.index.add(embeddings_array)

            # Add metadata
            self.metadata.extend(chunks)

            # Save
            self._save_index()
        except Exception as e:
            print(f"Error adding document: {e}")

    def is_empty(self) -> bool:
        """Check if index is empty"""
        return self.index is None or len(self.metadata) == 0

    def get_index_size(self) -> int:
        """Get number of vectors in index"""
        if self.index is None:
            return 0
        return self.index.ntotal

    def get_chunk_count(self) -> int:
        """Get number of chunks (same as index size)"""
        return self.get_index_size()


    def build_index(self):
        """Build FAISS index from PDFs in crop folder"""
        logger.info(f"=== BUILDING INDEX FOR {self.crop_folder.name} ===")
        
        # Load PDFs
        logger.debug(f"Loading PDFs from {self.crop_folder}")
        pdf_loader = PDFLoader(self.crop_folder)
        documents = pdf_loader.load_pdfs()

        if not documents:
            logger.error(f"No PDFs found in {self.crop_folder}")
            return

        logger.info(f"Loaded {len(documents)} documents")

        # Chunk documents
        logger.debug(f"Chunking {len(documents)} documents...")
        chunker = TextChunker()
        chunks = chunker.chunk_documents(documents)

        if not chunks:
            logger.error("No chunks created from documents")
            return

        logger.info(f"Created {len(chunks)} chunks")

        # Extract chunk texts
        chunk_texts = [chunk["text"] for chunk in chunks]

        # Create embeddings
        logger.info(f"Creating embeddings for {len(chunk_texts)} chunks...")
        try:
            embeddings = self.embedding_model.embed_texts(chunk_texts)
            embeddings_array = np.array(embeddings, dtype=np.float32)
            logger.info(f"Embeddings created: shape {embeddings_array.shape}")
        except Exception as e:
            logger.error(f"Failed to create embeddings: {e}", exc_info=True)
            return

        # Create FAISS index
        logger.debug(f"Creating FAISS index...")
        dimension = embeddings_array.shape[1]
        self._create_index(dimension)

        # Add embeddings to index
        logger.debug(f"Adding {len(embeddings_array)} vectors to index...")
        self.index.add(embeddings_array)

        # Store metadata
        self.metadata = chunks

        # Save index
        logger.debug(f"Saving index to {self.index_path}")
        try:
            self._save_index()
            logger.info(f"✓ Index saved successfully")
        except Exception as e:
            logger.error(f"Failed to save index: {e}", exc_info=True)
            return

        logger.info(f"=== INDEX BUILD COMPLETE: {len(chunks)} chunks ===")

    def search(self, query: str, top_k: int = 3) -> List[Tuple[str, float]]:
        """
        Search for similar chunks
        Returns list of (chunk_text, distance) tuples
        """
        if self.index is None or not self.metadata:
            return []

        # Embed query
        query_embedding = self.embedding_model.embed_text(query)
        query_array = np.array([query_embedding], dtype=np.float32)

        # Search
        distances, indices = self.index.search(query_array, min(top_k, len(self.metadata)))

        # Get results
        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx < len(self.metadata):
                chunk = self.metadata[int(idx)]
                results.append((chunk["text"], float(distance)))

        return results

    def add_document(self, document_text: str, source: str):
        """Add new document to index"""
        # Chunk document
        chunker = TextChunker()
        chunks = chunker.chunk_text(document_text, source=source)

        if not chunks:
            return

        # Embed chunks
        chunk_texts = [chunk["text"] for chunk in chunks]
        embeddings = self.embedding_model.embed_texts(chunk_texts)
        embeddings_array = np.array(embeddings, dtype=np.float32)

        # Initialize index if needed
        if self.index is None:
            dimension = embeddings_array.shape[1]
            self._create_index(dimension)

        # Add to index
        self.index.add(embeddings_array)

        # Add metadata
        self.metadata.extend(chunks)

        # Save
        self._save_index()

    def is_empty(self) -> bool:
        """Check if index is empty"""
        return self.index is None or len(self.metadata) == 0

    def get_index_size(self) -> int:
        """Get number of vectors in index"""
        if self.index is None:
            return 0
        return self.index.ntotal
