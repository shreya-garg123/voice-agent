from typing import Literal, Optional

from pydantic import BaseModel, Field

from db import log, pg, say, set_status
from detail_llm import llm
from rag import answer_question
from decision import LABELS, is_available

class Details(BaseModel):
    intent: Literal["proceed", "cancel", "not_home", "do_not_call"]
    problem: Optional[str] = Field(None, description="Appliance problem, in English")
    landmark: Optional[str] = None
    preferred_slot: Optional[Literal["10-12", "12-14", "14-16", "16-18"]] = None
    slot_unclear: bool = Field(False, description="True if the time is vague or hesitant")
    urgent: bool = Field(False, description="Fire, smoke, burning smell, spark or shock")
    customer_question: Optional[str] = Field(
        None, description="Any question the customer asked, even inside another answer")

extractor = llm.with_structured_output(Details)

QUESTIONS = [
    "What problem are you facing with the appliance?",
    "Please tell a landmark near your address.",
    "Which time slot do you prefer: 10-12, 12-2, 2-4 or 4-6?",
]
URGENT = ["burning", "smoke", "spark", "electric shock", "jalne", "jal raha", "dhua", "जलने", "धुआ"]
OPT_OUT = ["do not call", "don't call", "dont call", "stop calling", "call mat", "कॉल मत"]
NOT_HOME = ["not be home", "won't be home", "not at home", "ghar pe nahi", "ghar par nahi", "घर पर नहीं"]
YES = ["yes", "haan", "ha", "ok", "okay", "theek", "हाँ", "हां"]

def has(text, words):
    text = text.lower().replace("’", "'")
    return any(w in text for w in words)

def guard(customer_id, reply):
    if has(reply, OPT_OUT):
        with pg() as conn:
            conn.execute("UPDATE customers SET do_not_call = TRUE WHERE id = %s", (customer_id,))
        say("Understood, we will not call you again.")
        return "Customer asked not to be called; check the visit without calling"
    if has(reply, URGENT):
        say("Please stop using the appliance. Switch it off only if it is safe.")
        return "URGENT: possible fire or electrical risk"
    return None

def detail(state):
    cid = state["customer_id"]
    inputs = list(state.get("inputs", []))
    transcript = []

    def ask(question):
        say(question)
        reply = inputs.pop(0) if inputs else ""
        print("CUSTOMER:", reply or "(silent)")
        transcript.append({"agent": question, "customer": reply})
        return reply

    def finish(reason=None, **extra):
        log("transcripts", cid, {"turns": transcript})
        return {"inputs": inputs, "human_reason": reason, **extra}

    for question in QUESTIONS:
        reply = ask(question)
        reason = guard(cid, reply)
        if reason:
            return finish(reason)
        if has(reply, NOT_HOME):
            answer = ask("No problem. Do you want to reschedule or cancel?")
            reason = guard(cid, answer)
            if reason:
                return finish(reason)
            if "cancel" in answer.lower():
                set_status(cid, "cancelled")
                say("Your visit has been cancelled.")
                return finish(choice="2")
            return finish("Customer will not be home; new time needed")

    try:
        data = extractor.invoke(
            "Extract details from this repair-visit call. Replies may be in Hindi, "
            "English or Hinglish. Do not guess missing values. For a vague time, "
            "give the closest slot and set slot_unclear. 'After lunch' means "
            f"14-16.\n{transcript}")
        details = data.model_dump()
    except Exception as error:
        return finish(f"Extraction failed: {type(error).__name__}")

    log("extractions", cid, {"data": details})

    if data.intent == "cancel":
        set_status(cid, "cancelled")
        say("Your visit has been cancelled.")
        return finish(choice="2")
    if data.intent == "do_not_call":
        return finish(guard(cid, "do not call"))
    if data.urgent:
        return finish(guard(cid, "smoke"))
    if data.intent == "not_home":
        return finish("Customer will not be home")

    if data.customer_question:
        try:
            reply = answer_question(data.customer_question)
        except Exception as error:
            say("I don't have that information.")
            return finish(f"FAQ lookup failed: {type(error).__name__}: {error}")
        if not reply:
            say("I don't have that information.")
            return finish(f"Unanswered question: {data.customer_question}")
        say(reply)
        transcript.append({"agent": reply, "customer": ""})

    if not data.problem or not data.preferred_slot:
        return finish("Unclear details")
    # If the guessed slot is full, decision.py offers the free ones instead
    if data.slot_unclear and is_available(cid, data.preferred_slot):
        answer = ask(f"Should I note the {LABELS[data.preferred_slot]} slot? Yes or no.")
        words = answer.lower().replace(",", " ").split()
        if not words or words[0] not in YES:
            return finish("Time slot unclear")

    return finish(details=details)