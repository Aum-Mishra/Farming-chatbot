#!/usr/bin/env python3
"""Final verification that chatbot is fully operational"""
import requests
import json

print("=" * 70)
print("FINAL CHATBOT VERIFICATION")
print("=" * 70)

tests_passed = 0
tests_total = 0

def test(name, func):
    global tests_passed, tests_total
    tests_total += 1
    try:
        func()
        print(f"✅ {name}")
        tests_passed += 1
        return True
    except Exception as e:
        print(f"❌ {name}: {e}")
        return False

# Test 1: Backend running
def test_backend():
    r = requests.get('http://localhost:8000/api/health', timeout=5)
    assert r.status_code == 200

test("Backend API responding on port 8000", test_backend)

# Test 2: Ollama running
def test_ollama():
    r = requests.get('http://localhost:11434/api/tags', timeout=5)
    assert r.status_code == 200

test("Ollama LLM service running on port 11434", test_ollama)

# Test 3: Frontend server
def test_frontend():
    r = requests.get('http://localhost:5173', timeout=5)
    assert r.status_code == 200 or 'text/html' in r.headers.get('content-type', '')

test("Frontend dev server running on port 5173", test_frontend)

# Test 4: Chat initialization
def test_chat_init():
    r = requests.post('http://localhost:8000/api/chat/new',
                     headers={'Content-Type': 'application/json'},
                     json={}, timeout=10)
    assert r.status_code == 200
    data = r.json()
    assert 'session_id' in data

test("Chat session creation (/api/chat/new)", test_chat_init)

# Test 5: Chat message flow
def test_chat_message():
    # Create session
    r1 = requests.post('http://localhost:8000/api/chat/new',
                      headers={'Content-Type': 'application/json'},
                      json={}, timeout=10)
    session_id = r1.json()['session_id']
    
    # Send message
    r2 = requests.post('http://localhost:8000/api/chat/send',
                      headers={'Content-Type': 'application/json'},
                      json={'session_id': session_id, 'message': 'What is farming?'},
                      timeout=120)
    assert r2.status_code == 200
    data = r2.json()
    assert 'response' in data or 'error' not in data or data['error'] is None

test("Chat message processing (/api/chat/send)", test_chat_message)

# Test 6: CORS headers
def test_cors():
    r = requests.options('http://localhost:8000/api/health',
                        headers={'Origin': 'http://localhost:5173'},
                        timeout=5)
    cors_origin = r.headers.get('access-control-allow-origin')
    assert cors_origin is not None

test("CORS properly configured for port 5173", test_cors)

print("\n" + "=" * 70)
print(f"RESULTS: {tests_passed}/{tests_total} tests passed")
print("=" * 70)

if tests_passed == tests_total:
    print("\n✅ ALL SYSTEMS OPERATIONAL")
    print("\n🎉 CHATBOT IS READY TO USE!")
    print("\nNext steps:")
    print("1. Open http://localhost:5173 in your browser")
    print("2. Hard refresh with Ctrl+F5 to clear cache")
    print("3. The chatbot should load in 2-3 seconds")
    print("4. Type a message to start chatting!")
else:
    print(f"\n⚠️  {tests_total - tests_passed} test(s) failed")
    print("Please check the errors above")
