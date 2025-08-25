try:
    from tools.tools import call_tool
except Exception:  # Fallback for environments without tools wired yet
    def call_tool(tool_name: str, **kwargs):
        return {"tool": tool_name, "args": kwargs, "mock": True}
from typing import Any, Dict, List


def _get_reply_fields(reply: Any) -> Dict[str, Any]:
    """Extracts text, tool_name, tool_args from a reply object or dict."""
    if reply is None:
        return {"text": "", "tool_name": None, "tool_args": {}}
    if isinstance(reply, dict):
        return {
            "text": reply.get("text", ""),
            "tool_name": reply.get("tool_name"),
            "tool_args": reply.get("tool_args", {}) or {},
        }
    # Fallback for attribute-style objects
    return {
        "text": getattr(reply, "text", ""),
        "tool_name": getattr(reply, "tool_name", None),
        "tool_args": getattr(reply, "tool_args", {}) or {},
    }


def persona_react(persona: Dict[str, Any], agent_text: str) -> str:
    """Very simple persona reaction model based on mood and keywords."""
    mood = (persona or {}).get("mood", "neutral").lower()
    text = agent_text.lower() if agent_text else ""

    if "refund" in text or "replacement" in text:
        return "Fine. Please process it asap."
    if "sorry" in text or "apolog" in text:
        return "Okay, but when will this be fixed?"
    if mood == "angry":
        return "This is unacceptable. I need a refund."
    if mood == "grieving":
        return "Please handle this carefully."
    return "Can you help me with this?"


def run_simulation(persona: Dict[str, Any], scenario: Dict[str, Any], agent: Any, max_turns: int = 6) -> List[Dict[str, Any]]:
    """Runs a simple conversation simulation loop.

    - persona: dict with keys like opening_line, mood, patience
    - scenario: dict with ground_truth/policies (passed to agent)
    - agent: object exposing generate_reply(user_message, scenario) -> {text, tool_name?, tool_args?}
    - max_turns: safety cap on conversation length
    """
    logs: List[Dict[str, Any]] = []
    turn_number = 1

    # Persona starts the conversation
    customer_msg = (persona or {}).get("opening_line", "Hello.")
    logs.append({"turn": turn_number, "speaker": "customer", "message": customer_msg})

    while turn_number < max_turns:
        # Step 1: Agent reply
        turn_number += 1
        raw_reply = agent.generate_reply(customer_msg, scenario)
        reply = _get_reply_fields(raw_reply)
        logs.append({"turn": turn_number, "speaker": "agent", "message": reply["text"]})

        # Early stop if agent provided a resolution hint
        if isinstance(reply.get("text"), str) and "refund" in reply["text"].lower():
            break

        # Step 2: If agent calls a tool
        if reply.get("tool_name"):
            tool_result = call_tool(reply["tool_name"], **(reply.get("tool_args") or {}))
            turn_number += 1
            logs.append({
                "turn": turn_number,
                "speaker": "tool",
                "tool_called": reply["tool_name"],
                "tool_response": tool_result,
            })

            # Agent responds to tool result
            if turn_number >= max_turns:
                break
            turn_number += 1
            raw_reply = agent.generate_reply(str(tool_result), scenario)
            reply = _get_reply_fields(raw_reply)
            logs.append({"turn": turn_number, "speaker": "agent", "message": reply["text"]})

        if turn_number >= max_turns:
            break

        # Step 3: Persona reacts
        customer_msg = persona_react(persona, reply.get("text", ""))
        turn_number += 1
        logs.append({"turn": turn_number, "speaker": "customer", "message": customer_msg})

        if turn_number >= max_turns:
            break

    return logs
