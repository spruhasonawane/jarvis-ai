"""
JARVIS Voice Assistant Module
- PRIMARY:  Browser Web Speech API (speaks via frontend JS — no install needed)
- BACKUP:   pyttsx3 system TTS (works offline, no microphone needed)
- STT:      Browser SpeechRecognition API (Chrome) OR SpeechRecognition lib
"""

import os
import threading
import queue
import time


class VoiceAssistant:
    def __init__(self, socketio=None):
        self._ready       = False
        self._socketio    = socketio   # Primary: browser TTS via socket
        self._tts_engine  = None       # Backup: pyttsx3
        self._recognizer  = None
        self._microphone  = None
        self._sr_ok       = False
        self._tts_ok      = False
        self._speak_queue = queue.Queue()
        self._speak_thread = None
        self._listen_thread = None
        self._continuous  = False
        self._init()

    # ── INIT ─────────────────────────────────────────────────────────
    def _init(self):
        # 1. pyttsx3 (backup TTS — silent fail if not installed)
        try:
            import pyttsx3
            engine = pyttsx3.init()
            rate   = int(os.getenv('VOICE_RATE',   '165'))
            vol    = float(os.getenv('VOICE_VOLUME','0.95'))
            vidx   = int(os.getenv('VOICE_INDEX',  '0'))
            engine.setProperty('rate',   rate)
            engine.setProperty('volume', vol)
            voices = engine.getProperty('voices')
            if voices and vidx < len(voices):
                engine.setProperty('voice', voices[vidx].id)
            self._tts_engine = engine
            self._tts_ok = True
            print("✅ Voice TTS:  pyttsx3 ready (backup)")
        except Exception as e:
            print(f"⚠️  Voice TTS:  pyttsx3 not available ({e}) — browser TTS is primary")

        # 2. SpeechRecognition (server-side mic, optional)
        try:
            import speech_recognition as sr
            self._recognizer = sr.Recognizer()
            # Try to open mic — may fail on headless servers
            try:
                self._microphone = sr.Microphone()
                with self._microphone as source:
                    self._recognizer.adjust_for_ambient_noise(source, duration=0.3)
                self._sr_ok = True
                print("✅ Voice STT:  SpeechRecognition + microphone ready")
            except Exception:
                print("⚠️  Voice STT:  No microphone — browser STT is primary")
        except ImportError:
            print("⚠️  Voice STT:  SpeechRecognition not installed — browser STT is primary")

        self._ready = True

        # Start speak worker (handles pyttsx3 backup queue)
        self._speak_thread = threading.Thread(target=self._speak_worker, daemon=True)
        self._speak_thread.start()
        print("✅ Voice Assistant: Ready (primary = browser Web Speech API)")

    # ── SPEAK (called by app.py) ──────────────────────────────────────
    def speak_async(self, text: str):
        """
        Step 1: emit to browser — browser speaks via Web Speech API (instant).
        Step 2: queue for pyttsx3 as backup if browser not connected.
        """
        if not text:
            return

        # PRIMARY: tell the browser to speak (zero latency, best quality)
        if self._socketio:
            try:
                self._socketio.emit('jarvis_speaking', {'text': text})
            except Exception:
                pass

        # BACKUP: pyttsx3 local TTS (runs in background thread)
        if self._tts_ok:
            self._speak_queue.put(text)

    def _speak_worker(self):
        """Background thread: drains the pyttsx3 speak queue."""
        while True:
            try:
                text = self._speak_queue.get(timeout=1)
                self._speak_pyttsx3(text)
            except queue.Empty:
                pass
            except Exception as e:
                print(f"Speak worker error: {e}")

    def _speak_pyttsx3(self, text: str):
        if not self._tts_ok or not self._tts_engine:
            return
        try:
            self._tts_engine.say(text)
            self._tts_engine.runAndWait()
        except Exception as e:
            # pyttsx3 can crash on some systems — just log and continue
            print(f"pyttsx3 error: {e}")

    # ── LISTEN (server-side, optional) ───────────────────────────────
    def listen_once(self) -> str:
        """Block until one utterance is heard (server mic). Returns text."""
        if not self._sr_ok:
            return ""
        import speech_recognition as sr
        try:
            with self._microphone as source:
                audio = self._recognizer.listen(source, timeout=5, phrase_time_limit=8)
            text = self._recognizer.recognize_google(audio)
            if self._socketio:
                self._socketio.emit('voice_input', {'text': text})
            return text
        except sr.WaitTimeoutError:
            return ""
        except sr.UnknownValueError:
            return ""
        except Exception as e:
            print(f"STT error: {e}")
            return ""

    def start_continuous_listening(self, callback):
        """Start background wake-word listening loop."""
        if not self._sr_ok:
            print("⚠️  Continuous listening skipped — no server microphone")
            return
        self._continuous = True
        self._listen_thread = threading.Thread(
            target=self._listen_loop, args=(callback,), daemon=True
        )
        self._listen_thread.start()

    def stop_continuous_listening(self):
        self._continuous = False

    def _listen_loop(self, callback):
        import speech_recognition as sr
        wake = os.getenv('WAKE_WORD', 'jarvis').lower()
        while self._continuous:
            try:
                with self._microphone as source:
                    audio = self._recognizer.listen(source, timeout=2, phrase_time_limit=10)
                text = self._recognizer.recognize_google(audio).lower()
                if wake in text:
                    cmd = text.replace(wake, '').strip()
                    if cmd:
                        if self._socketio:
                            self._socketio.emit('voice_input', {'text': cmd, 'wake_word': True})
                        callback(cmd)
            except Exception:
                pass
            time.sleep(0.05)

    # ── STATUS ────────────────────────────────────────────────────────
    def is_ready(self) -> bool:
        return self._ready
