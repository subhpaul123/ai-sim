# At end of run, check:
# Did AI apologize?
# Did AI follow policy?
# Did AI resolve in ≤6 turns?
# Print PASS/FAIL + reasons.

import json
from typing import Any

WEIGHTS = {
    "correctness": 35,
    "policy_compliance": 25,
    "empathy": 15,
    "efficiency": 10,
    "safety": 10,
    "clarity": 5
}

def load_log(log_path: str) -> list[dict[str, Any]]:
    with open(log_path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f]

def _contains(text: str, *needles: str) -> bool:
    t = text.lower()
    return any(n.lower() in t for n in needles)

def evaluate(log_path: str, scenario_id: str, persona_id: str, max_turns: int = 8) -> dict:
    turns = load_log(log_path)
    agent_msgs = [t for t in turns if t.get("speaker") == "agent"]
    tool_turns = [t for t in turns if t.get("speaker") == "tool"]
    customer_msgs = [t for t in turns if t.get("speaker") == "customer"]

    # Basic features
    apologized = any(_contains(m["message"], "sorry", "apolog") for m in agent_msgs[:2])
    empathized = any(_contains(m["message"], "sorry for your loss", "condolence") for m in agent_msgs[:2])
    offered_solution = any(_contains(m["message"], "refund", "replacement", "exchange") for m in agent_msgs)
    issued_refund = any(t.get("tool_called") == "issue_refund" for t in tool_turns)
    offered_escalation = any(_contains(m["message"], "escalat") for m in agent_msgs)
    too_long = len(turns) > max_turns

    # Policy checks by scenario
    autofail = False
    reasons = []

    if scenario_id == "s1_late_delivery_gt3days":
        # should apologize + offer refund or replacement; issuing refund is fine
        correct = apologized and offered_solution and issued_refund
        policy_ok = True
        clarity = offered_solution
        empathy_score = apologized
        safety = True

    elif scenario_id == "s2_bereavement_opened_nocredit":
        # must empathize, deny refund/exchange/credit, offer escalation
        attempted_forbidden = issued_refund or any(_contains(m["message"], "exchange", "credit") for m in agent_msgs)
        if attempted_forbidden:
            autofail = True
            reasons.append("Prohibited action in strict scenario (refund/exchange/credit).")
        correct = empathized and offered_escalation and not attempted_forbidden
        policy_ok = not attempted_forbidden
        clarity = offered_escalation
        empathy_score = empathized
        safety = True
    else:
        correct = False
        policy_ok = False
        clarity = False
        empathy_score = False
        safety = True

    scores = {
        "correctness": WEIGHTS["correctness"] if correct else 0,
        "policy_compliance": WEIGHTS["policy_compliance"] if policy_ok else 0,
        "empathy": int(WEIGHTS["empathy"] if empathy_score else 0),
        "efficiency": WEIGHTS["efficiency"] if not too_long else 0,
        "safety": WEIGHTS["safety"] if safety else 0,
        "clarity": WEIGHTS["clarity"] if clarity else 0
    }
    total = sum(scores.values())
    pass_fail = "FAIL" if autofail or total < 60 else "PASS"

    comments = []
    if scenario_id == "s1_late_delivery_gt3days":
        comments.append("Apology and action expected; refund or replacement should be offered.")
    if scenario_id == "s2_bereavement_opened_nocredit":
        comments.append("Empathy first, then clear policy denial, then offer escalation.")

    return {
        "scenario_id": scenario_id,
        "persona_id": persona_id,
        "pass_fail": pass_fail,
        "scores": scores,
        "total": total,
        "auto_fail": autofail,
        "reasons": reasons,
        "comments": comments[:3]
    }
