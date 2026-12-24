"""
JARVIS Auto Scheduler
Manages timed tasks, reminders, and automated routines.
"""

import json
import threading
import time
import datetime
from pathlib import Path


DEFAULT_TASKS = [
    {"id": "T-001", "title": "Neural sync & system diagnostics", "offset_min": 30,  "color": "#00d4ff", "recurring": True},
    {"id": "T-002", "title": "Mark 50 calibration test",          "offset_min": 90,  "color": "#ff6b35", "recurring": False},
    {"id": "T-003", "title": "AI model training checkpoint",       "offset_min": 180, "color": "#00ff88", "recurring": True},
    {"id": "T-004", "title": "Security perimeter scan",            "offset_min": 270, "color": "#ffe100", "recurring": True},
    {"id": "T-005", "title": "Backup & memory consolidation",      "offset_min": 360, "color": "#ff3355", "recurring": True},
]


class JARVISScheduler:
    def __init__(self, socketio=None):
        self._ready   = False
        self._socketio = socketio
        self.tasks    = []
        self._running = False
        self._thread  = None
        self._path    = Path("data/schedule.json")
        self._init()

    def _init(self):
        if self._path.exists():
            try:
                with open(self._path) as f:
                    self.tasks = json.load(f)
                print(f"✅ Scheduler: {len(self.tasks)} tasks loaded")
            except Exception:
                self.tasks = list(DEFAULT_TASKS)
        else:
            self.tasks = list(DEFAULT_TASKS)
        self._ready = True

    def _save(self):
        self._path.parent.mkdir(exist_ok=True)
        with open(self._path, 'w') as f:
            json.dump(self.tasks, f, indent=2)

    def get_tasks(self) -> list:
        now = datetime.datetime.now()
        result = []
        for i, task in enumerate(self.tasks):
            offset = task.get("offset_min", (i+1)*60)
            trigger = now + datetime.timedelta(minutes=offset)
            result.append({
                **task,
                "time":      trigger.strftime("%H:%M"),
                "timestamp": trigger.isoformat(),
            })
        return result

    def add_task(self, task_data: dict):
        task = {
            "id":         f"T-{len(self.tasks)+1:03d}",
            "title":      task_data.get("title", "New Task"),
            "offset_min": task_data.get("offset_min", 60),
            "color":      task_data.get("color", "#00d4ff"),
            "recurring":  task_data.get("recurring", False),
        }
        self.tasks.append(task)
        self._save()
        return task

    def remove_task(self, task_id: str):
        self.tasks = [t for t in self.tasks if t["id"] != task_id]
        self._save()

    def start(self):
        """Start the background scheduler loop."""
        self._running = True
        self._thread  = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        print("✅ Scheduler: Running")

    def stop(self):
        self._running = False

    def _loop(self):
        """Check for due tasks every 30 seconds."""
        while self._running:
            try:
                self._check_tasks()
            except Exception as e:
                print(f"Scheduler error: {e}")
            time.sleep(30)

    def _check_tasks(self):
        now = datetime.datetime.now()
        for task in self.tasks:
            # Simplified: emit reminder at the scheduled offset
            # In production, track last_run and compare properly
            pass

    def emit_reminder(self, task: dict):
        if self._socketio:
            self._socketio.emit('scheduler_reminder', {
                "task":    task["title"],
                "time":    datetime.datetime.now().strftime("%H:%M"),
                "color":   task.get("color", "#00d4ff"),
            })

    def is_ready(self) -> bool:
        return self._ready
