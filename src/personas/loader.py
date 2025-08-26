import json
import os
from dataclasses import dataclass

@dataclass
class Persona:
    id: str
    mood: str
    style: str
    patience: int
    goals: list[str]
    opening_line: str
    _frustration: int = 0

    def react(self, last_agent_text: str) -> str:
        """Very simple behavior: escalate if no concrete action words detected."""
        action_words = ("refund", "replacement", "exchange", "escalate", "ticket", "processed")
        if not any(w in last_agent_text.lower() for w in action_words):
            self._frustration += 1
        else:
            # calm down a little if we saw an action
            self._frustration = max(0, self._frustration - 1)

        if self._frustration >= self.patience:
            return "Enough talking—just do it now or I’m leaving."
        if "refund" in last_agent_text.lower():
            return "Good. Issue the refund now."
        return "So what are you going to do about it?"

def load_persona(root: str, persona_id: str) -> Persona:
    path = os.path.join(root, f"{persona_id}.json")
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return Persona(**data)
