"""
Run this in your JARVIS folder:
  python test_mediapipe.py
It will tell you exactly what is wrong with MediaPipe.
"""
import sys
print(f"Python: {sys.version}")
print(f"Path: {sys.executable}\n")

print("=" * 50)
print("TEST 1 — import mediapipe")
try:
    import mediapipe as mp
    print(f"  OK  version = {mp.__version__}")
except Exception as e:
    print(f"  FAIL  {e}")

print("\nTEST 2 — mediapipe.python.solutions.hands")
try:
    from mediapipe.python.solutions.hands import Hands
    print("  OK  Hands class imported")
except Exception as e:
    print(f"  FAIL  {e}")

print("\nTEST 3 — create Hands() instance")
try:
    from mediapipe.python.solutions.hands import Hands
    h = Hands(static_image_mode=False, max_num_hands=1,
              min_detection_confidence=0.5, min_tracking_confidence=0.5)
    print("  OK  Hands() created successfully")
    h.close()
except Exception as e:
    print(f"  FAIL  {e}")

print("\nTEST 4 — mp.solutions.hands (legacy)")
try:
    import mediapipe as mp
    h = mp.solutions.hands.Hands()
    print("  OK  legacy API works")
    h.close()
except Exception as e:
    print(f"  FAIL  {e}")

print("\nTEST 5 — cv2")
try:
    import cv2
    print(f"  OK  OpenCV {cv2.__version__}")
except Exception as e:
    print(f"  FAIL  {e}")

print("\nTEST 6 — numpy")
try:
    import numpy as np
    print(f"  OK  NumPy {np.__version__}")
except Exception as e:
    print(f"  FAIL  {e}")

print("\n" + "=" * 50)
print("Copy the output above and share it.")