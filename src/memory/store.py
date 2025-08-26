from dataclasses import dataclass, field
from typing import Any
import hashlib
import json
from collections import deque

@dataclass
class MemoryStore:
    slots: dict[str, Any] = field(default_factory=dict)
    recent_turns: deque[str] = field(default_factory=lambda: deque(maxlen=6))
    summary: str = ""

    def put_slot(self, key: str, value: Any) -> None:
        self.slots[key] = value

    def append_turn(self, speaker: str, text: str) -> None:
        self.recent_turns.append(f"{speaker}: {text}")

    def build_summary(self) -> None:
        # Simple abstractive-ish summary: truncate recent facts into a line
        key_bits = [f"{k}={v}" for k, v in self.slots.items()]
        self.summary = " | ".join(key_bits)[:240]

    def snapshot_hash(self) -> str:
        payload = {"slots": self.slots, "summary": self.summary, "recent": list(self.recent_turns)}
        s = json.dumps(payload, sort_keys=True, ensure_ascii=False)
        return hashlib.sha1(s.encode("utf-8")).hexdigest()

    def as_prompt_blocks(self) -> str:
        recent = "\n".join(list(self.recent_turns))
        return f"[SLOTS] {self.slots}\n[SUMMARY] {self.summary}\n[RECENT]\n{recent}"
