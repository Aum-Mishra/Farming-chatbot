#!/usr/bin/env python3
"""
Quick validation that the chatbot system is running properly
"""

import requests
import time
import sys

def test_backend():
    """Test backend is running"""
    try:
        r = requests.get('http://localhost:8000/docs', timeout=5)
        if r.status_code == 200:
            print("✓ Backend is running on port 8000")
            return True
    except Exception as e:
        print(f"✗ Backend not responding: {e}")
        return False

def test_ollama():
    """Test Ollama is running"""
    try:
        r = requests.get('http://localhost:11434/api/tags', timeout=5)
        if r.status_code == 200:
            print("✓ Ollama is running on port 11434")
            return True
    except Exception as e:
        print(f"✗ Ollama not responding: {e}")
        return False

def test_frontend_build():
    """Test frontend is built"""
    from pathlib import Path
    frontend_build = Path("Design Chatbot UI/dist/index.html")
    if frontend_build.exists():
        print("✓ Frontend is built")
        return True
    else:
        print("✗ Frontend not built")
        return False

def main():
    print("=" * 50)
    print("CHATBOT SYSTEM VALIDATION")
    print("=" * 50)
    
    results = []
    
    # Test components
    print("\n[1/3] Testing Backend...")
    results.append(test_backend())
    
    print("\n[2/3] Testing Ollama...")
    results.append(test_ollama())
    
    print("\n[3/3] Testing Frontend Build...")
    results.append(test_frontend_build())
    
    print("\n" + "=" * 50)
    if all(results):
        print("✓ ALL SYSTEMS READY!")
        print("\nAccess the chatbot at:")
        print("  Frontend: http://localhost:5180")
        print("  API Docs: http://localhost:8000/docs")
        print("=" * 50)
        return 0
    else:
        print("✗ Some systems failed validation")
        print("=" * 50)
        return 1

if __name__ == "__main__":
    sys.exit(main())
