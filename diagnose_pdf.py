#!/usr/bin/env python3
"""Diagnostic script to check PDF extraction and chunking"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "backend"))
sys.path.insert(0, str(Path(__file__).parent / "backend" / "rag"))

from rag.pdf_loader import PDFLoader
from rag.chunking import TextChunker
from config import CROPS_DIR

def diagnose_wheat():
    """Check what's happening with wheat crop"""
    print("=" * 60)
    print("WHEAT CROP DIAGNOSTIC")
    print("=" * 60)
    
    crop_folder = CROPS_DIR / "wheat"
    print(f"\nCrop folder: {crop_folder}")
    print(f"Exists: {crop_folder.exists()}")
    
    if not crop_folder.exists():
        print("❌ Crop folder doesn't exist!")
        return
    
    # List files
    print("\nFiles in folder:")
    for f in crop_folder.iterdir():
        print(f"  - {f.name} ({f.stat().st_size} bytes)")
    
    # Try to load PDFs
    print("\nTesting PDF loading...")
    pdf_loader = PDFLoader(crop_folder)
    documents = pdf_loader.load_pdfs()
    
    print(f"Documents loaded: {len(documents)}")
    for filename, text in documents:
        print(f"\n  📄 {filename}")
        print(f"     Text length: {len(text)} chars")
        print(f"     First 100 chars: {text[:100]}...")
        
        if len(text) == 0:
            print(f"     ⚠️  EMPTY - PDF extraction failed!")
        else:
            print(f"     ✅ Text extracted")
    
    # Try to chunk
    print("\nTesting chunking...")
    chunker = TextChunker()
    all_chunks = chunker.chunk_documents(documents)
    
    print(f"Chunks created: {len(all_chunks)}")
    if all_chunks:
        for i, chunk in enumerate(all_chunks[:3]):
            print(f"\n  Chunk {i+1}:")
            print(f"    Text: {chunk['text'][:80]}...")
            print(f"    Source: {chunk['source']}")
    else:
        print("  ❌ NO CHUNKS CREATED!")
    
    # Check metadata pickle
    print("\nChecking metadata files...")
    metadata_path = crop_folder / "metadata.pkl"
    index_path = crop_folder / "index.faiss"
    
    print(f"  metadata.pkl exists: {metadata_path.exists()}")
    print(f"  index.faiss exists: {index_path.exists()}")
    
    if metadata_path.exists():
        import pickle
        with open(metadata_path, 'rb') as f:
            metadata = pickle.load(f)
        print(f"  metadata.pkl chunks: {len(metadata)}")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    diagnose_wheat()
