from typing import Any

def get_order_status(order_id: str) -> dict[str, Any]:
    # Deterministic stub for MVP
    if order_id == "OID123":
        return {"order_id": order_id, "status": "delayed", "days_delayed": 3}
    return {"order_id": order_id, "status": "delivered", "days_delayed": 0}

def issue_refund(order_id: str, amount: int) -> dict[str, Any]:
    return {"order_id": order_id, "amount": amount, "message": f"Refund of ₹{amount} processed"}

def escalate_case(order_id: str, reason: str) -> dict[str, Any]:
    return {"order_id": order_id, "ticket": "TICKET-001", "reason": reason}

TOOLS = {
    "get_order_status": get_order_status,
    "issue_refund": issue_refund,
    "escalate_case": escalate_case
}

def call_tool(tool_name: str, **kwargs):
    fn = TOOLS.get(tool_name)
    if not fn:
        return {"error": f"Tool {tool_name} not found"}
    return fn(**kwargs)

def is_tool_allowed(scenario_id: str, tool_name: str) -> bool:
    """Simple gating: in strict scenario block refunds/exchanges/credits."""
    if scenario_id == "s2_bereavement_opened_nocredit" and tool_name == "issue_refund":
        return False
    return True
