#!/usr/bin/env python3
"""
JARVIS Setup Script
Run this ONCE before starting JARVIS.
  python setup.py
"""
import subprocess, sys, os
from pathlib import Path

def run(cmd):
    print(f"  $ {cmd}")
    subprocess.run(cmd, shell=True, check=False)

def main():
    print("\n" + "="*55)
    print(" ⚡  JARVIS  —  SETUP")
    print("="*55 + "\n")

    # Create data dirs
    for d in ["data", "data/faces"]:
        Path(d).mkdir(parents=True, exist_ok=True)
    print("✅ Directories created\n")

    # Install packages in order (some have deps)
    packages = [
        "flask flask-socketio flask-cors python-dotenv",
        "opencv-python pillow numpy requests psutil",
        "pyttsx3 SpeechRecognition",
        "anthropic",
        "schedule eventlet",
    ]
    for group in packages:
        run(f"{sys.executable} -m pip install {group} --quiet")

    print("\n── Optional (may fail on some systems) ──")
    optional = ["mediapipe", "fer", "deepface", "pyaudio"]
    for pkg in optional:
        print(f"  Installing {pkg}...")
        result = subprocess.run(
            f"{sys.executable} -m pip install {pkg} --quiet",
            shell=True, capture_output=True
        )
        status = "✅" if result.returncode == 0 else "⚠️ (optional — skipped)"
        print(f"  {status} {pkg}")

    print("\n" + "="*55)
    print("  ✅  Setup complete!")
    print("\n  NEXT STEPS:")
    print("  1. Add your Anthropic API key to .env")
    print("     ANTHROPIC_API_KEY=sk-ant-...")
    print("  2. Run:  python app.py")
    print("  3. Open: http://localhost:5000")
    print("="*55 + "\n")

if __name__ == "__main__":
    main()
