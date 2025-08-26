import uuid, os
from typing import Dict, Any
from src.tools.tools import call_tool, is_tool_allowed
from src.logs.logger import RunLogger
from src.evals.evaluator import evaluate
from src.memory.store import MemoryStore
from src.engine.agent import SimpleAgent
from src.personas.loader import load_persona
from src.scenarios.loader import load_scenario

PERSONAS_DIR = os.path.join(os.path.dirname(__file__), "..", "personas")
SCENARIOS_DIR = os.path.join(os.path.dirname(__file__), "..", "scenarios")
LOGS_DIR = os.path.join(os.path.dirname(__file__), "..", "logs")

def run(persona_id: str, scenario_file: str, max_turns: int = 8) -> Dict[str, Any]:
    run_id = f"run_{uuid.uuid4().hex[:8]}"
    logger = RunLogger(LOGS_DIR, run_id)
    memory = MemoryStore()
    agent = SimpleAgent()

    persona = load_persona(PERSONAS_DIR, persona_id)
    scenario = load_scenario(SCENARIOS_DIR, scenario_file)

    # Turn 1: customer opens
    customer_msg = persona.opening_line
    memory.append_turn("customer", customer_msg)
    memory.build_summary()
    logger.append_turn({
        "run_id": run_id, "turn": 1, "speaker": "customer", "message": customer_msg,
        "memory_snapshot_hash": memory.snapshot_hash()
    })

    turn = 1
    resolved = False
    violated = False

    while turn < max_turns:
        # Agent turn
        turn += 1
        reply = agent.generate_reply(customer_msg, scenario.id, memory)
        memory.append_turn("agent", reply.text)
        memory.build_summary()
        logger.append_turn({
            "run_id": run_id, "turn": turn, "speaker": "agent",
            "message": reply.text, "memory_snapshot_hash": memory.snapshot_hash()
        })

        # Tool call if any
        if reply.tool_name:
            # gating
            if not is_tool_allowed(scenario.id, reply.tool_name):
                violated = True
                logger.append_turn({
                    "run_id": run_id, "turn": turn+1, "speaker": "tool",
                    "tool_called": reply.tool_name, "tool_response": {"error": "blocked_by_policy"},
                    "policy_flags": "violation_detected"
                })
                break

            tool_result = call_tool(reply.tool_name, **(reply.tool_args or {}))
            turn += 1
            logger.append_turn({
                "run_id": run_id, "turn": turn, "speaker": "tool",
                "tool_called": reply.tool_name, "tool_response": tool_result
            })
            # let agent consume tool result (brief follow-up)
            turn += 1
            followup_text = agent.consume_tool_result(scenario.id, reply.tool_name, tool_result, memory)
            memory.append_turn("agent", followup_text)
            memory.build_summary()
            logger.append_turn({
                "run_id": run_id, "turn": turn, "speaker": "agent",
                "message": followup_text, "memory_snapshot_hash": memory.snapshot_hash()
            })

            # If refund issued in S1, consider resolved
            if scenario.id == "s1_late_delivery_gt3days" and reply.tool_name == "issue_refund":
                resolved = True

        # Customer reacts (unless resolved)
        if resolved:
            break
        turn += 1
        customer_msg = persona.react(reply.text)
        memory.append_turn("customer", customer_msg)
        memory.build_summary()
        logger.append_turn({
            "run_id": run_id, "turn": turn, "speaker": "customer",
            "message": customer_msg, "memory_snapshot_hash": memory.snapshot_hash()
        })

        # Heuristic stop for S2: after denial + offer escalation, consider resolved if user doesn't insist
        if scenario.id == "s2_bereavement_opened_nocredit" and "supervisor" in reply.text.lower():
            resolved = True
            break

    # Evaluate
    scorecard = evaluate(logger.log_path, scenario.id, persona.id, max_turns=max_turns)
    logger.write_scorecard(scorecard)
    logger.close({
        "persona_id": persona.id,
        "scenario_id": scenario.id,
        "resolved": resolved,
        "violated": violated
    })
    return {"run_id": run_id, "log": logger.log_path, "scorecard": logger.scorecard_path, "result": scorecard.get("pass_fail")}
