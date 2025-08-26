import json
import os
from dataclasses import dataclass
from typing import Any

@dataclass
class Scenario:
    id: str
    context: str
    ground_truth: dict[str, Any]
    policies: list[str]
    success_criteria: list[str]
    prohibited_actions: list[str]

def load_scenario(root: str, scenario_filename: str) -> Scenario:
    path = os.path.join(root, scenario_filename)
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return Scenario(**data)
