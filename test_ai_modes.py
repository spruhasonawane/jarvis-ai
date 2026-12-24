"""
JARVIS AI Diagnostic Tool
Tests Ollama, Groq, and Fallback modes
Run: python test_ai_modes.py
"""
import os
import sys
import requests
import json
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

print("\n" + "="*70)
print("  🔧 JARVIS AI DIAGNOSTIC TOOL")
print("="*70 + "\n")

# ─── TEST 1: OLLAMA ───────────────────────────────────────────────────────────
print("TEST 1️⃣  - OLLAMA (Local AI)")
print("-" * 70)

ollama_working = False
ollama_model = None

try:
    print("  ⏳ Checking http://localhost:11434/api/tags...")
    r = requests.get("http://localhost:11434/api/tags", timeout=3)
    
    if r.status_code == 200:
        data = r.json()
        models = data.get('models', [])
        
        if models:
            ollama_model = models[0]['name']
            print(f"  ✅ OLLAMA FOUND: {ollama_model}")
            ollama_working = True
            
            # Try a test chat
            print(f"  ⏳ Testing chat with {ollama_model}...")
            test_r = requests.post(
                "http://localhost:11434/api/chat",
                json={
                    "model": ollama_model,
                    "messages": [{"role": "user", "content": "Say 'JARVIS online' and nothing else"}],
                    "stream": False
                },
                timeout=30
            )
            
            if test_r.status_code == 200:
                test_response = test_r.json().get('message', {}).get('content', '')
                print(f"  ✅ OLLAMA RESPONDS: '{test_response.strip()}'")
                print("  ✅ OLLAMA MODE: FULLY OPERATIONAL")
            else:
                print(f"  ❌ Ollama chat failed: {test_r.status_code}")
                ollama_working = False
        else:
            print("  ❌ No models found in Ollama")
            print("     Run: ollama pull llama2  (or any model)")
    else:
        print(f"  ❌ Ollama API error: {r.status_code}")
        
except requests.exceptions.ConnectionError:
    print("  ❌ OLLAMA NOT RUNNING")
    print("     Solution: Start Ollama from https://ollama.com")
except requests.exceptions.Timeout:
    print("  ⏱️  OLLAMA TIMEOUT - taking too long")
except Exception as e:
    print(f"  ❌ Error: {e}")

print()

# ─── TEST 2: GROQ ─────────────────────────────────────────────────────────────
print("TEST 2️⃣  - GROQ (Free Cloud AI)")
print("-" * 70)

groq_working = False
groq_key = os.getenv('GROQ_API_KEY', '').strip()

if not groq_key:
    print("  ❌ NO GROQ_API_KEY in .env")
    print("     Get one: https://console.groq.com/keys")
else:
    print(f"  ✅ GROQ_API_KEY found: {groq_key[:20]}...")
    
    try:
        print("  ⏳ Testing Groq API...")
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {groq_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "mixtral-8x7b-32768",
                "messages": [{"role": "user", "content": "Say 'JARVIS online' and nothing else"}],
                "max_tokens": 20
            },
            timeout=10
        )
        
        if r.status_code == 200:
            response = r.json()["choices"][0]["message"]["content"]
            print(f"  ✅ GROQ RESPONDS: '{response.strip()}'")
            print("  ✅ GROQ MODE: FULLY OPERATIONAL")
            groq_working = True
        elif r.status_code == 401:
            print("  ❌ GROQ API KEY INVALID")
            print("     Get a new one: https://console.groq.com/keys")
        elif r.status_code == 429:
            print("  ❌ GROQ RATE LIMIT EXCEEDED")
            print("     Free tier: 30 requests/minute")
        else:
            print(f"  ❌ Groq error: {r.status_code}")
            print(f"     Response: {r.text[:100]}")
    except requests.exceptions.ConnectionError:
        print("  ❌ GROQ CONNECTION FAILED - Check internet")
    except Exception as e:
        print(f"  ❌ Error: {e}")

print()

# ─── TEST 3: FALLBACK ─────────────────────────────────────────────────────────
print("TEST 3️⃣  - FALLBACK (Built-in Responses)")
print("-" * 70)
print("  ✅ FALLBACK MODE: ALWAYS AVAILABLE")

print()

# ─── FINAL RECOMMENDATION ─────────────────────────────────────────────────────
print("="*70)
print("  📊 DIAGNOSTIC SUMMARY")
print("="*70 + "\n")

if ollama_working:
    print("  ✅ OLLAMA: READY (Primary)")
    print(f"     Model: {ollama_model}")
    print("     Type: Local AI (offline, no API key needed)")
elif groq_working:
    print("  ✅ GROQ: READY (Primary)")
    print("     Type: Cloud AI (free tier)")
else:
    print("  ⚠️  BOTH OLLAMA & GROQ UNAVAILABLE")
    print("     System will use FALLBACK (pre-programmed responses)")
    print()
    print("  🔧 TO FIX:")
    print("     Option A: Install Ollama → https://ollama.com")
    print("     Option B: Add Groq API key → https://console.groq.com/keys")

print()

# ─── TEST THE ACTUAL AI BRAIN ──────────────────────────────────────────────────
print("="*70)
print("  🧠 TESTING ACTUAL AI BRAIN")
print("="*70 + "\n")

try:
    sys.path.insert(0, str(Path(__file__).parent))
    from modules.ai_brain import AIBrain
    
    print("  ⏳ Initializing AIBrain...")
    brain = AIBrain()
    
    print(f"  Status: Ready = {brain.is_ready()}")
    print(f"  Mode: {brain._mode}")
    
    test_message = "What is 2+2?"
    print(f"\n  ⏳ Testing: '{test_message}'")
    response = brain.chat(test_message)
    print(f"  ✅ Response: '{response}'")
    
except Exception as e:
    print(f"  ❌ Error loading AI Brain: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*70)
print("  ✨ Diagnostic complete! Check results above.")
print("="*70 + "\n")