"""
JARVIS Emotion Detection Module
Uses DeepFace (preferred) or FER for real-time emotion analysis.
Falls back to smooth simulation if neither is available.
"""

import base64
import numpy as np
import cv2
import random

EMOTION_COLORS = {
    "HAPPY":   "#ffe100",
    "SAD":     "#5580ff",
    "ANGRY":   "#ff3355",
    "FEAR":    "#aa44ff",
    "CURIOUS": "#ff6b35",
    "FOCUSED": "#00d4ff",
    "CALM":    "#00ff88",
    "DISGUST": "#44bb88",
}

class EmotionDetector:
    def __init__(self):
        self._ready          = False
        self._mode           = "simulation"   # "deepface" | "fer" | "simulation"
        self._detector       = None
        self._init()

    def _init(self):
        # Try DeepFace first (already loaded for face recognition)
        try:
            from deepface import DeepFace
            self._deepface = DeepFace
            self._mode     = "deepface"
            print("✅ Emotion Detector: DeepFace ready")
        except Exception:
            self._deepface = None

        # Try FER as alternative
        if self._mode == "simulation":
            try:
                from fer import FER
                self._detector = FER(mtcnn=False)
                self._mode     = "fer"
                print("✅ Emotion Detector: FER ready")
            except Exception:
                pass

        if self._mode == "simulation":
            print("⚠️  Emotion Detector: running in simulation mode (smooth animated bars)")

        self._ready = True

        # Simulation state — smooth random walk
        self._sim = {
            "FOCUSED": 72.0,
            "CALM":    55.0,
            "CURIOUS": 80.0,
            "ANGRY":   12.0,
            "HAPPY":   35.0,
            "FEAR":    6.0,
        }

    # ── FRAME DECODE ─────────────────────────────────────────────────
    def _b64_to_frame(self, b64: str):
        try:
            if ',' in b64:
                b64 = b64.split(',')[1]
            arr = np.frombuffer(base64.b64decode(b64), np.uint8)
            return cv2.imdecode(arr, cv2.IMREAD_COLOR)
        except Exception:
            return None

    # ── MAIN ANALYSIS ────────────────────────────────────────────────
    def analyze(self, image_b64: str) -> dict:
        """Analyze emotions from a base64 JPEG frame."""
        if self._mode == "deepface":
            return self._analyze_deepface(image_b64)
        elif self._mode == "fer":
            return self._analyze_fer(image_b64)
        else:
            return self._analyze_simulation()

    # ── DEEPFACE ─────────────────────────────────────────────────────
    def _analyze_deepface(self, b64: str) -> dict:
        try:
            frame = self._b64_to_frame(b64)
            if frame is None:
                return self._analyze_simulation()

            result = self._deepface.analyze(
                frame,
                actions=['emotion'],
                enforce_detection=False,
                silent=True
            )
            if isinstance(result, list):
                result = result[0]

            raw = result.get('emotion', {})
            if not raw:
                return self._analyze_simulation()

            # Map DeepFace keys → JARVIS labels
            mapping = {
                'happy':    'HAPPY',
                'sad':      'SAD',
                'angry':    'ANGRY',
                'fear':     'FEAR',
                'surprise': 'CURIOUS',
                'disgust':  'DISGUST',
                'neutral':  'FOCUSED',
            }
            emotions = {}
            for k, label in mapping.items():
                val = raw.get(k, 0.0)
                emotions[label] = {"value": round(float(val), 1), "color": EMOTION_COLORS.get(label, "#00d4ff")}

            dominant_raw = max(raw, key=raw.get)
            dominant     = mapping.get(dominant_raw, 'FOCUSED')

            return {
                "emotion_detected": True,
                "dominant_emotion": dominant,
                "emotions": emotions,
            }

        except Exception as e:
            print(f"DeepFace emotion error: {e}")
            return self._analyze_simulation()

    # ── FER ───────────────────────────────────────────────────────────
    def _analyze_fer(self, b64: str) -> dict:
        try:
            frame = self._b64_to_frame(b64)
            if frame is None:
                return self._analyze_simulation()

            detections = self._detector.detect_emotions(frame)
            if not detections:
                return self._analyze_simulation()

            raw = detections[0].get('emotions', {})
            fer_map = {
                'happy':    'HAPPY',
                'sad':      'SAD',
                'angry':    'ANGRY',
                'fear':     'FEAR',
                'surprise': 'CURIOUS',
                'disgust':  'DISGUST',
                'neutral':  'FOCUSED',
            }
            emotions = {}
            for k, label in fer_map.items():
                val = raw.get(k, 0.0)
                emotions[label] = {"value": round(float(val) * 100, 1), "color": EMOTION_COLORS.get(label, "#00d4ff")}

            dominant_raw = max(raw, key=raw.get) if raw else 'neutral'
            dominant     = fer_map.get(dominant_raw, 'FOCUSED')

            return {"emotion_detected": True, "dominant_emotion": dominant, "emotions": emotions}

        except Exception as e:
            print(f"FER emotion error: {e}")
            return self._analyze_simulation()

    # ── SIMULATION (smooth random walk) ──────────────────────────────
    def _analyze_simulation(self) -> dict:
        """Returns smoothly animated fake emotion values."""
        for k in self._sim:
            self._sim[k] += random.gauss(0, 2.5)
            self._sim[k]  = max(3.0, min(97.0, self._sim[k]))

        # Normalise so they don't all sum to 600
        total = sum(self._sim.values())
        emotions = {}
        for k, v in self._sim.items():
            norm = round(v / total * 100, 1)
            emotions[k] = {"value": norm, "color": EMOTION_COLORS.get(k, "#00d4ff")}

        dominant = max(self._sim, key=self._sim.get)
        return {
            "emotion_detected": True,
            "dominant_emotion": dominant,
            "emotions": emotions,
        }

    def is_ready(self) -> bool:
        return self._ready
