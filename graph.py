from typing import Optional, TypedDict

from langgraph.graph import END, START, StateGraph

from db import log, pg, save_response, say, set_status
from detail import detail, guard
from decision import decision

MENU = "Press 1 to confirm tomorrow's visit, 2 to cancel, 3 to reschedule."

class CallState(TypedDict, total=False):
    customer_id: int
    inputs: list[str]        # simulated replies, "" means no answer
    wrong_count: int
    no_answer_count: int
    choice: str
    human_reason: Optional[str]
    details: dict

def call(state: CallState):
    inputs = list(state.get("inputs", []))
    say(MENU)
    key = inputs.pop(0).strip() if inputs else ""
    print("CUSTOMER:", key or "(no answer)")

    update = {"inputs": inputs}
    if key in ("1", "2", "3"):
        update["choice"] = key
        response = key
    elif key == "":
        update["choice"] = "no_answer"
        update["no_answer_count"] = state.get("no_answer_count", 0) + 1
        response = "no_answer"
    else:
        update["choice"] = "wrong_key"
        update["wrong_count"] = state.get("wrong_count", 0) + 1
        response = "wrong_key"
        say("That is not a valid option.")

    reason = guard(state["customer_id"], key)
    if reason:
        update["choice"] = "handoff"
        update["human_reason"] = reason    

    save_response(state["customer_id"], response, key)
    return update

def route_call(state: CallState):
    choice = state["choice"]
    if choice == "handoff":
        return "human"
    if choice == "1":
        return "confirm"
    if choice == "2":
        return "cancel"
    if choice == "3":
        return "reschedule"
    if choice == "no_answer":
        return "call" if state["no_answer_count"] < 2 else "human"   # 1 retry
    return "call" if state["wrong_count"] < 3 else "human"           # 2 repeats

def confirm(state: CallState):
    set_status(state["customer_id"], "confirmed")
    say("Thank you, your visit is confirmed.")
    return {}

def cancel(state: CallState):
    set_status(state["customer_id"], "cancelled")   # frees the slot
    say("Your visit has been cancelled.")
    return {}

def reschedule(state: CallState):
    say("Sure, let's find a new time.")
    return {}

def human(state: CallState):
    reason = state.get("human_reason")
    if not reason:
        reason = ("No answer after retry; visit kept" if state["choice"] == "no_answer"
              else "Invalid key entered 3 times")
    say("Our team member will contact you.")
    log("decision_logs", state["customer_id"], {"decision": "human", "reason": reason})
    set_status(state["customer_id"], "needs_review")
    return {"human_reason": reason}

builder = StateGraph(CallState)
for node in (call, confirm, cancel, reschedule, detail, decision, human):
    builder.add_node(node.__name__, node)

builder.add_edge(START, "call")
builder.add_conditional_edges(
    "call", route_call, ["call", "confirm", "cancel", "reschedule", "human"])
builder.add_edge("confirm", "detail")
builder.add_edge("reschedule", "detail")
builder.add_conditional_edges(
    "detail", lambda s: "human" if s.get("human_reason") else "decision",
    ["human", "decision"])
builder.add_edge("cancel", "decision")
builder.add_conditional_edges(
    "decision", lambda s: "human" if s.get("human_reason") else END, ["human", END])
builder.add_edge("human", END)

graph = builder.compile()