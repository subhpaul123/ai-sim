#Each turn, save:
##turn_number, speaker, message, tool_called, tool_response.

import json, os, datetime
from typing import Any

class RunLogger:
    def __init__(self, logs_dir: str, run_id: str):
        self.logs_dir = logs_dir
        os.makedirs(logs_dir, exist_ok=True)
        self.run_id = run_id
        self.log_path = os.path.join(logs_dir, f"{run_id}.jsonl")
        self.meta_path = os.path.join(logs_dir, f"{run_id}_meta.json")
        self.scorecard_path = os.path.join(logs_dir, f"{run_id}_scorecard.json")
        self.started_at = datetime.datetime.utcnow().isoformat()

    def append_turn(self, obj: dict) -> None:
        obj = {"ts": datetime.datetime.utcnow().isoformat(), **obj}
        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")

    def write_scorecard(self, scorecard: dict) -> None:
        with open(self.scorecard_path, "w", encoding="utf-8") as f:
            json.dump(scorecard, f, ensure_ascii=False, indent=2)

    def close(self, meta: dict) -> None:
        meta = {
            "run_id": self.run_id,
            "started_at": self.started_at,
            "ended_at": datetime.datetime.utcnow().isoformat(),
            **meta
        }
        with open(self.meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
