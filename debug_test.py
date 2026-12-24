"""
Run this to test if chat is working:
  py debug_test.py
"""
import requests, json

BASE = "http://localhost:5000"
print("Testing JARVIS chat API...\n")

tests = ["hello", "what time is it", "who are you", "tell me a joke", "status"]

for msg in tests:
    try:
        r = requests.post(f"{BASE}/api/chat",
            json={"message": msg},
            headers={"Content-Type": "application/json"},
            timeout=10)
        print(f"Q: {msg}")
        print(f"Status: {r.status_code}")
        print(f"Raw response: {r.text[:200]}")
        try:
            data = r.json()
            print(f"Parsed: {data}")
        except:
            print("Could not parse JSON")
        print("-"*40)
    except Exception as e:
        print(f"ERROR for '{msg}': {e}")
        print("-"*40)
