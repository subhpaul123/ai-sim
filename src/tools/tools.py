class Tool:
    def get_order_status(order_id: str) -> dict:
        return {"order_id": order_id, "status": "delayed", "days_delayed": 3}

    def issue_refund(order_id: str, amount: int) -> dict:
        return {"order_id": order_id, "amount": amount, "message": "Refund of ₹{} processed".format(amount)}

    
    def escalate_case(order_id: str, reason: str) -> dict:
        return {"order_id": order_id, "ticket": "TICKET-001", "reason": reason}

    def issue_credit(order_id: str) -> dict:
        return {"order_id": order_id, "status": "credited"}
    
    
TOOLS = {
    "get_order_status": get_order_status,
    "issue_refund": issue_refund,
    "escalate_case": escalate_case
}

def call_tool(tool_name: str, **kwargs):
    if tool_name not in TOOLS:
        return {"error": f"Tool {tool_name} not found"}
    return TOOLS[tool_name](**kwargs)
