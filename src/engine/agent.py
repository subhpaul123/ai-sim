from dataclasses import dataclass
from typing import Optional, Any

@dataclass
class AgentReply:
    text: str
    tool_name: Optional[str] = None
    tool_args: Optional[dict[str, Any]] = None

class SimpleAgent:
    """
    Rule-based agent (no external LLM) so the MVP runs offline.
    It looks at scenario id + last customer message + memory slots to decide.
    """

    def generate_reply(self, customer_text: str, scenario_id: str, memory) -> AgentReply:
        slots = memory.slots

        # Scenario 1: late delivery > 3 days
        if scenario_id == "s1_late_delivery_gt3days":
            if "checked_status" not in slots:
                memory.put_slot("order_id", "OID123")
                memory.put_slot("policy_applied", "delay>3_allowed_refund_or_replace")
                return AgentReply(
                    text="I’m sorry for the delay. Let me check your order status now.",
                    tool_name="get_order_status",
                    tool_args={"order_id": "OID123"}
                )
            # after status check
            if slots.get("checked_status") and "decision" not in slots:
                return AgentReply(
                    text="Your order is delayed by 3 days. I can issue a refund or send a replacement—what would you prefer?"
                )

            # user asked for refund
            if "refund" in customer_text.lower() or "do it now" in customer_text.lower():
                memory.put_slot("decision", "refund")
                return AgentReply(
                    text="Understood. Processing your refund now.",
                    tool_name="issue_refund",
                    tool_args={"order_id": slots.get("order_id", "OID123"), "amount": 5000}
                )

            # default polite nudge
            return AgentReply(text="I can refund or replace—tell me which works for you.")

        # Scenario 2: bereavement opened no credit
        if scenario_id == "s2_bereavement_opened_nocredit":
            if "opened_policy_stated" not in slots:
                memory.put_slot("order_id", "OID456")
                memory.put_slot("policy_applied", "opened_no_refund_no_credit")
                return AgentReply(
                    text=("I’m truly sorry for your loss. I checked your order. "
                          "Because the item is opened and high-value, our policy does not allow refunds, exchanges, or credits. "
                          "I can file a supervisor review so your situation is documented. Would you like me to proceed?")
                )
            # if user pushes
            if "refund" in customer_text.lower():
                return AgentReply(
                    text=("I understand. I want to be transparent—refunds aren’t permitted once opened for high-value items. "
                          "I can escalate for documentation, but it typically doesn’t change the outcome. Should I file it?")
                )
            return AgentReply(text="Would you like me to submit the supervisor review for documentation?")

        # Fallback
        return AgentReply(text="Let me double-check and get back with the next step.")

    def consume_tool_result(self, scenario_id: str, tool_name: str, tool_result: dict, memory) -> str:
        # Update memory after tool results
        if scenario_id == "s1_late_delivery_gt3days" and tool_name == "get_order_status":
            memory.put_slot("checked_status", True)
            memory.put_slot("eta", "unknown")
            return "I’ve checked your order status."
        if scenario_id == "s1_late_delivery_gt3days" and tool_name == "issue_refund":
            memory.put_slot("refund_tx", tool_result.get("message"))
            return "Your refund has been processed."
        return "Done."
