"""
JARVIS - Main Flask Application
Run: py app.py
"""
import os, json, base64, threading, time, psutil, datetime
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_CPP_MIN_LOG_LEVEL']  = '3'

from pathlib import Path
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
from flask_cors import CORS

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'jarvis_secret_2024')
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

print("⚡ Initializing JARVIS systems...")

from modules.ai_brain        import AIBrain
from modules.face_recognition import FaceRecognitionModule
from modules.emotion_detector import EmotionDetector
from modules.gesture_control  import GestureController
from modules.voice_assistant  import VoiceAssistant
from modules.smart_room       import SmartRoom
from modules.memory_bank      import MemoryBank
from modules.scheduler        import JARVISScheduler

ai_brain     = AIBrain()
face_module  = FaceRecognitionModule()
emotion_det  = EmotionDetector()
gesture_ctrl = GestureController()
voice_asst   = VoiceAssistant(socketio)
smart_room   = SmartRoom(socketio)
memory_bank  = MemoryBank()
scheduler    = JARVISScheduler(socketio)

# ── ROUTES ────────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/status')
def status():
    return jsonify({"status":"online","timestamp":datetime.datetime.now().isoformat()})

# ── CHAT — THE CRITICAL ROUTE ─────────────────────────────────────────────────
@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data     = request.get_json(force=True, silent=True) or {}
        user_msg = str(data.get('message', '')).strip()

        if not user_msg:
            return jsonify({"response": "I did not receive a message, sir. Please try again."})

        context  = memory_bank.get_context()
        response = ai_brain.chat(user_msg, context)

        if not response or not response.strip():
            response = "Understood, sir. Command acknowledged."

        # Save to memory
        memory_bank.add_entry(f"User: {user_msg}")
        memory_bank.add_entry(f"JARVIS: {response[:80]}")

        # Speak via browser
        socketio.emit('jarvis_speaking', {'text': response})

        print(f"  USER: {user_msg}")
        print(f"JARVIS: {response}")

        return jsonify({"response": response, "status": "ok"})

    except Exception as e:
        print(f"Chat route error: {e}")
        fallback = "I encountered an issue processing that, sir. Please try again."
        return jsonify({"response": fallback, "status": "error"})

# ── FACE ──────────────────────────────────────────────────────────────────────
@app.route('/api/face/frame', methods=['POST'])
def face_frame():
    try:
        data       = request.get_json(force=True, silent=True) or {}
        image_b64  = data.get('image','')
        if not image_b64:
            return jsonify({"face_detected": False})
        face_result    = face_module.analyze(image_b64)
        emotion_result = emotion_det.analyze(image_b64)
        result = {**face_result, **emotion_result}
        socketio.emit('face_update', result)
        return jsonify(result)
    except Exception as e:
        return jsonify({"face_detected": False, "error": str(e)})

# ── GESTURE ───────────────────────────────────────────────────────────────────
@app.route('/api/gesture/frame', methods=['POST'])
def gesture_frame():
    try:
        data      = request.get_json(force=True, silent=True) or {}
        image_b64 = data.get('image','')
        result    = gesture_ctrl.detect(image_b64)
        if result.get('gesture'):
            action = gesture_ctrl.execute_action(result['gesture'])
            result['action'] = action
            socketio.emit('gesture_detected', result)
            voice_asst.speak_async(action)
        return jsonify(result)
    except Exception as e:
        return jsonify({"gesture": None, "error": str(e)})

# ── SMART ROOM ────────────────────────────────────────────────────────────────
@app.route('/api/room/devices', methods=['GET'])
def get_devices():
    return jsonify(smart_room.get_all_devices())

@app.route('/api/room/toggle', methods=['POST'])
def toggle_device():
    data      = request.get_json(force=True, silent=True) or {}
    device_id = data.get('device_id')
    result    = smart_room.toggle(device_id)
    socketio.emit('room_update', smart_room.get_all_devices())
    return jsonify(result)

@app.route('/api/room/scene', methods=['POST'])
def set_scene():
    data   = request.get_json(force=True, silent=True) or {}
    scene  = data.get('scene','default')
    result = smart_room.apply_scene(scene)
    socketio.emit('room_update', smart_room.get_all_devices())
    return jsonify(result)

# ── MEMORY ────────────────────────────────────────────────────────────────────
@app.route('/api/memory', methods=['GET'])
def get_memory():
    return jsonify(memory_bank.get_all())

@app.route('/api/memory/add', methods=['POST'])
def add_memory():
    data  = request.get_json(force=True, silent=True) or {}
    entry = data.get('entry','')
    memory_bank.add_entry(entry, manual=True)
    return jsonify({"success": True, "count": memory_bank.count()})

# ── SCHEDULE ──────────────────────────────────────────────────────────────────
@app.route('/api/schedule', methods=['GET'])
def get_schedule():
    return jsonify(scheduler.get_tasks())

# ── SYSTEM STATS ──────────────────────────────────────────────────────────────
@app.route('/api/system/stats')
def system_stats():
    return jsonify({
        "cpu":    round(psutil.cpu_percent(interval=0.1), 1),
        "ram":    round(psutil.virtual_memory().percent, 1),
        "ram_gb": round(psutil.virtual_memory().used / (1024**3), 1),
        "temp":   get_cpu_temp(),
        "net":    get_net_speed(),
        "disk":   round(psutil.disk_usage('/').percent, 1),
    })

# ── VOICE ─────────────────────────────────────────────────────────────────────
@app.route('/api/voice/speak', methods=['POST'])
def speak():
    data = request.get_json(force=True, silent=True) or {}
    text = data.get('text','')
    voice_asst.speak_async(text)
    return jsonify({"success": True})

# ── SOCKET EVENTS ─────────────────────────────────────────────────────────────
@socketio.on('connect')
def on_connect():
    emit('jarvis_ready', {
        "message": "JARVIS online. All systems initialized. Welcome back",
        "timestamp": datetime.datetime.now().isoformat()
    })

@socketio.on('voice_command')
def on_voice_command(data):
    text = data.get('text','').strip()
    if text:
        context  = memory_bank.get_context()
        response = ai_brain.chat(text, context)
        emit('chat_response', {'from':'JARVIS','text': response})
        voice_asst.speak_async(response)

# ── HELPERS ───────────────────────────────────────────────────────────────────
def get_cpu_temp():
    try:
        temps = psutil.sensors_temperatures()
        if temps:
            for name, entries in temps.items():
                if entries:
                    return round(entries[0].current, 1)
    except Exception:
        pass
    return round(35 + psutil.cpu_percent() * 0.15, 1)

_last_net  = psutil.net_io_counters()
_last_time = time.time()
def get_net_speed():
    global _last_net, _last_time
    curr    = psutil.net_io_counters()
    now     = time.time()
    elapsed = now - _last_time
    if elapsed < 0.1:
        return 0.0
    speed = (curr.bytes_sent + curr.bytes_recv - _last_net.bytes_sent - _last_net.bytes_recv) / elapsed / (1024**2)
    _last_net  = curr
    _last_time = now
    return round(speed, 2)

def emit_stats():
    while True:
        try:
            socketio.emit('system_stats', {
                "cpu":    round(psutil.cpu_percent(interval=1), 1),
                "ram":    round(psutil.virtual_memory().percent, 1),
                "ram_gb": round(psutil.virtual_memory().used / (1024**3), 1),
                "temp":   get_cpu_temp(),
                "net":    get_net_speed(),
                "disk":   round(psutil.disk_usage('/').percent, 1),
            })
        except Exception:
            pass
        time.sleep(3)

if __name__ == '__main__':
    threading.Thread(target=emit_stats, daemon=True).start()
    scheduler.start()
    print("\n" + "="*55)
    print("  ⚡  JARVIS  —  ONLINE")
    print("  🌐  Open Chrome: http://localhost:5000")
    print("="*55 + "\n")
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)