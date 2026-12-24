"""
JARVIS Memory Bank
Persistent storage for AI context, user preferences, and learned behaviors.
"""

import json
import datetime
from pathlib import Path


class MemoryBank:
    def __init__(self):
        self._ready = False
        self.entries = []
        self.preferences = {}
        self._path = Path("data/memory.json")
        self._init()

    def _init(self):
        self._path.parent.mkdir(exist_ok=True)
        if self._path.exists():
            try:
                with open(self._path) as f:
                    data = json.load(f)
                self.entries     = data.get("entries", [])
                self.preferences = data.get("preferences", {})
                print(f"✅ Memory Bank: {len(self.entries)} records loaded")
            except Exception as e:
                print(f"⚠️  Memory Bank: load error — {e}")
                self._seed_default()
        else:
            self._seed_default()
        self._ready = True

    def _seed_default(self):
        now = datetime.datetime.now().isoformat()
        self.entries = [
            {"id": "M-001", "text": "User prefers concise briefings at 7:00 AM", "ts": now, "manual": True},
            {"id": "M-002", "text": "Arc Reactor maintenance scheduled this Friday", "ts": now, "manual": True},
            {"id": "M-003", "text": "Workshop temperature preference: 21°C", "ts": now, "manual": True},
            {"id": "M-004", "text": "Security clearance level: ULTRA", "ts": now, "manual": True},
            {"id": "M-005", "text": "Currently working on Mark 50 suit AI integration", "ts": now, "manual": True},
        ]
        self._save()

    def _save(self):
        with open(self._path, 'w') as f:
            json.dump({"entries": self.entries, "preferences": self.preferences}, f, indent=2)

    def _next_id(self) -> str:
        n = len(self.entries) + 1
        return f"M-{n:03d}"

    def add_entry(self, text: str, manual: bool = False):
        entry = {
            "id":     self._next_id(),
            "text":   text,
            "ts":     datetime.datetime.now().isoformat(),
            "manual": manual,
        }
        self.entries.insert(0, entry)
        # Cap at 500 auto entries
        auto_entries = [e for e in self.entries if not e["manual"]]
        manual_entries = [e for e in self.entries if e["manual"]]
        if len(auto_entries) > 400:
            auto_entries = auto_entries[:400]
        self.entries = manual_entries + auto_entries
        self._save()
        return entry

    def get_all(self) -> dict:
        return {
            "count":   len(self.entries),
            "entries": self.entries[:50],  # Return latest 50
        }

    def get_context(self, n: int = 10) -> str:
        """Return last N entries as a context string for the AI."""
        recent = self.entries[:n]
        if not recent:
            return ""
        lines = [f"- [{e['id']}] {e['text']}" for e in recent]
        return "\n".join(lines)

    def search(self, query: str) -> list:
        query_lower = query.lower()
        return [e for e in self.entries if query_lower in e["text"].lower()]

    def set_preference(self, key: str, value):
        self.preferences[key] = value
        self._save()

    def get_preference(self, key: str, default=None):
        return self.preferences.get(key, default)

    def count(self) -> int:
        return len(self.entries)

    def is_ready(self) -> bool:
        return self._ready
