"""
JARVIS Smart Room Automation Module
Controls virtual/real smart home devices.
Extend with real hardware APIs (Philips Hue, Home Assistant, etc.)
"""

import json
import time
from pathlib import Path


DEFAULT_DEVICES = {
    "lights": {
        "id": "lights", "name": "Lights", "icon": "💡",
        "active": True,  "value": 80, "unit": "%",
        "status_on": "ON — {value}%", "status_off": "OFF",
        "category": "lighting"
    },
    "climate": {
        "id": "climate", "name": "Climate", "icon": "❄️",
        "active": False, "value": 21, "unit": "°C",
        "status_on": "ON — {value}°C", "status_off": "OFF — {value}°C",
        "category": "environment"
    },
    "security": {
        "id": "security", "name": "Security", "icon": "🔒",
        "active": True,  "value": None, "unit": None,
        "status_on": "ARMED", "status_off": "DISARMED",
        "category": "security"
    },
    "comms": {
        "id": "comms", "name": "Comms", "icon": "📡",
        "active": False, "value": None, "unit": None,
        "status_on": "ACTIVE", "status_off": "STANDBY",
        "category": "network"
    },
    "bots": {
        "id": "bots", "name": "Bots", "icon": "🤖",
        "active": True,  "value": 3,   "unit": None,
        "status_on": "{value} ACTIVE", "status_off": "IDLE",
        "category": "automation"
    },
    "audio": {
        "id": "audio", "name": "Audio", "icon": "🎵",
        "active": False, "value": 60,  "unit": "%",
        "status_on": "PLAYING — {value}%", "status_off": "SILENT",
        "category": "media"
    },
    "display": {
        "id": "display", "name": "AR Display", "icon": "📺",
        "active": True,  "value": 100, "unit": "%",
        "status_on": "ON — {value}%", "status_off": "OFF",
        "category": "display"
    },
    "workshop": {
        "id": "workshop", "name": "Workshop", "icon": "🔧",
        "active": False, "value": None, "unit": None,
        "status_on": "OPERATIONAL", "status_off": "LOCKED",
        "category": "automation"
    },
}

SCENES = {
    "work": {
        "lights": True, "climate": True, "security": True,
        "comms": True,  "bots": True,   "audio": False,
        "display": True, "workshop": False,
    },
    "movie": {
        "lights": False, "climate": True,  "security": True,
        "comms": False,  "bots": False,    "audio": True,
        "display": True,  "workshop": False,
    },
    "sleep": {
        "lights": False, "climate": True,  "security": True,
        "comms": False,  "bots": False,    "audio": False,
        "display": False, "workshop": False,
    },
    "party": {
        "lights": True,  "climate": True,  "security": False,
        "comms": True,   "bots": True,     "audio": True,
        "display": True,  "workshop": False,
    },
    "away": {
        "lights": False, "climate": False, "security": True,
        "comms": True,   "bots": True,     "audio": False,
        "display": False, "workshop": False,
    },
}


class SmartRoom:
    def __init__(self, socketio=None):
        self._ready = False
        self._socketio = socketio
        self.devices = {}
        self._init()

    def _init(self):
        state_path = Path("data/room_state.json")
        if state_path.exists():
            try:
                with open(state_path) as f:
                    saved = json.load(f)
                self.devices = saved
                print("✅ Smart Room: State restored")
            except Exception:
                self.devices = dict(DEFAULT_DEVICES)
        else:
            self.devices = {k: dict(v) for k, v in DEFAULT_DEVICES.items()}
        self._ready = True
        print("✅ Smart Room: Ready")

    def _save_state(self):
        path = Path("data/room_state.json")
        path.parent.mkdir(exist_ok=True)
        with open(path, 'w') as f:
            json.dump(self.devices, f, indent=2)

    def _format_status(self, device: dict) -> str:
        tpl = device["status_on"] if device["active"] else device["status_off"]
        if device.get("value") is not None:
            return tpl.format(value=device["value"])
        return tpl

    def get_all_devices(self) -> list:
        result = []
        for dev in self.devices.values():
            result.append({**dev, "status_text": self._format_status(dev)})
        return result

    def toggle(self, device_id: str) -> dict:
        if device_id not in self.devices:
            return {"error": f"Device '{device_id}' not found"}
        dev = self.devices[device_id]
        dev["active"] = not dev["active"]
        self._save_state()
        self._hook_real_hardware(device_id, dev["active"])
        return {**dev, "status_text": self._format_status(dev)}

    def set_device(self, device_id: str, active: bool, value=None) -> dict:
        if device_id not in self.devices:
            return {"error": "Device not found"}
        dev = self.devices[device_id]
        dev["active"] = active
        if value is not None:
            dev["value"] = value
        self._save_state()
        return {**dev, "status_text": self._format_status(dev)}

    def apply_scene(self, scene_name: str) -> dict:
        scene = SCENES.get(scene_name.lower())
        if not scene:
            return {"error": f"Scene '{scene_name}' not found"}
        for device_id, active in scene.items():
            if device_id in self.devices:
                self.devices[device_id]["active"] = active
        self._save_state()
        return {"scene": scene_name, "devices": self.get_all_devices()}

    def _hook_real_hardware(self, device_id: str, active: bool):
        """
        Extend this method to control real hardware.
        Examples:
          - Philips Hue: requests.put(hue_bridge_url, ...)
          - Home Assistant: requests.post(ha_api, ...)
          - GPIO (Raspberry Pi): GPIO.output(pin, active)
          - MQTT: mqtt_client.publish(topic, payload)
        """
        pass  # placeholder for real integrations

    def get_active_count(self) -> int:
        return sum(1 for d in self.devices.values() if d["active"])

    def is_ready(self) -> bool:
        return self._ready
