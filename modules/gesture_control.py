import base64
import numpy as np
import cv2
import math
import os
import urllib.request

GESTURE_ACTIONS = {
    "OPEN_PALM":   "Attention mode activated. All systems standing by.",
    "FIST":        "Systems locked. Security protocols fully engaged.",
    "PEACE":       "AR overlay toggled. Holographic display active.",
    "THUMBS_UP":   "Command confirmed. Executing now.",
    "THUMBS_DOWN": "Command cancelled. Reverting to previous state.",
    "POINTING":    "Navigation target acquired. Plotting course.",
    "OK":          "Affirmative. Operation approved and running.",
    "CALL_ME":     "Opening secure communications channel.",
    "ROCK":        "Audio systems activated. Ready to play.",
    "THREE":       "Alert level three. Enhanced monitoring enabled.",
}

MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"
MODEL_PATH = os.path.join(os.path.dirname(__file__), "hand_landmarker.task")


class GestureController:

    def __init__(self):
        self._ready = False
        self._mp_available = False
        self._landmarker = None
        self._setup()

    def _setup(self):
        try:
            import mediapipe as mp
            from mediapipe.tasks import python as mp_python
            from mediapipe.tasks.python import vision as mp_vision

            # Download model file if not present
            if not os.path.exists(MODEL_PATH):
                print("Gesture Control: Downloading hand landmark model (~9MB)...")
                try:
                    urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
                    print("Gesture Control: Model downloaded OK")
                except Exception as e:
                    print(f"Gesture Control: Model download failed ({e}) - use emoji buttons")
                    self._ready = True
                    return

            # Build landmarker
            base_options = mp_python.BaseOptions(model_asset_path=MODEL_PATH)
            options = mp_vision.HandLandmarkerOptions(
                base_options=base_options,
                num_hands=1,
                min_hand_detection_confidence=0.5,
                min_hand_presence_confidence=0.5,
                min_tracking_confidence=0.5,
            )
            self._landmarker = mp_vision.HandLandmarker.create_from_options(options)
            self._mp_available = True
            print("Gesture Control: MediaPipe Tasks API ready")

        except Exception as e:
            print(f"Gesture Control: MediaPipe not available ({e}) - use emoji buttons")

        self._ready = True

    def _b64_to_frame(self, b64_string):
        try:
            if ',' in b64_string:
                b64_string = b64_string.split(',')[1]
            img_bytes = base64.b64decode(b64_string)
            np_arr = np.frombuffer(img_bytes, np.uint8)
            return cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        except Exception:
            return None

    def detect(self, image_b64):
        result = {"gesture": None, "confidence": 0, "landmarks": [], "emoji": "hand"}
        if not image_b64 or not self._mp_available:
            return result
        try:
            import mediapipe as mp
            frame = self._b64_to_frame(image_b64)
            if frame is None:
                return result

            # Convert BGR to RGB then to MediaPipe Image
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

            detection = self._landmarker.detect(mp_image)
            if not detection.hand_landmarks:
                return result

            lm = detection.hand_landmarks[0]
            gesture = self._classify(lm)
            lm_list = [{"x": l.x, "y": l.y, "z": l.z} for l in lm]

            result["gesture"] = gesture
            result["confidence"] = 93.0
            result["landmarks"] = lm_list
            result["emoji"] = gesture if gesture else "hand"

        except Exception as e:
            print(f"Gesture detection error: {e}")
        return result

    def _classify(self, lm):
        def up(tip, pip):
            return lm[tip].y < lm[pip].y

        idx_up   = up(8,  6)
        mid_up   = up(12, 10)
        ring_up  = up(16, 14)
        pinky_up = up(20, 18)
        thumb_up = lm[4].y < lm[3].y
        thumb_dn = lm[4].y > lm[3].y + 0.05
        n_up = sum([idx_up, mid_up, ring_up, pinky_up])

        if n_up == 4 and thumb_up:   return "OPEN_PALM"
        if n_up == 0 and not thumb_up: return "FIST"
        if idx_up and mid_up and not ring_up and not pinky_up: return "PEACE"
        if n_up == 0 and thumb_up:   return "THUMBS_UP"
        if n_up == 0 and thumb_dn:   return "THUMBS_DOWN"
        if idx_up and not mid_up and not ring_up and not pinky_up: return "POINTING"
        if idx_up and pinky_up and not mid_up and not ring_up: return "ROCK"
        if not idx_up and not mid_up and not ring_up and pinky_up and thumb_up: return "CALL_ME"
        if idx_up and mid_up and ring_up and not pinky_up: return "THREE"
        if not any([idx_up, mid_up, ring_up, pinky_up]):
            dist = math.dist((lm[4].x, lm[4].y), (lm[8].x, lm[8].y))
            if dist < 0.06: return "OK"
        return None

    def execute_action(self, gesture):
        return GESTURE_ACTIONS.get(gesture, "Gesture recognized.")

    def is_ready(self):
        return self._ready