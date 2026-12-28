from db import book_slot, log, pg, say, set_status

LABELS = {"10-12": "10-12", "12-14": "12-2", "14-16": "2-4", "16-18": "4-6"}

def move_slot(cid, slot):
    """True if the customer now holds this slot. Old booking is freed only on success."""
    with pg() as conn:
        old_id, date, old_slot = conn.execute(
            "SELECT id, visit_date, slot FROM schedule WHERE customer_id = %s AND status <> 'cancelled'",
            (cid,)).fetchone()
        if old_slot == slot:
            return True
        if book_slot(conn, cid, date, slot, "confirmed", "Customer preference") is None:
            return False
        conn.execute("UPDATE schedule SET status = 'cancelled', reason = 'Moved' WHERE id = %s", (old_id,))
        return True

def free_slots():
    with pg() as conn:
        full = {r[0] for r in conn.execute(
            """SELECT slot FROM schedule WHERE status <> 'cancelled'
               GROUP BY slot HAVING count(*) >= (SELECT count(*) FROM technicians)""")}
    return [s for s in LABELS if s not in full]

def is_available(cid, slot):
    with pg() as conn:
        own = conn.execute(
            "SELECT 1 FROM schedule WHERE customer_id = %s AND slot = %s AND status <> 'cancelled'",
            (cid, slot)).fetchone()
    return bool(own) or slot in free_slots()

def read_slot(reply):
    text = reply.lower().replace(" to ", "-").replace(" se ", "-")
    for slot, label in LABELS.items():
        if slot in text or label in text:
            return slot
    return None

def fill_freed_slots():
    with pg() as conn:
        freed = conn.execute(
            """SELECT DISTINCT technician_id, visit_date, slot FROM schedule c
               WHERE status = 'cancelled' AND NOT EXISTS (
                 SELECT 1 FROM schedule a WHERE a.status <> 'cancelled'
                 AND a.technician_id = c.technician_id
                 AND a.visit_date = c.visit_date AND a.slot = c.slot)""").fetchall()
        for tech, date, slot in freed:
            person = conn.execute(
                """SELECT w.id, w.customer_id, w.priority FROM waiting_list w
                   JOIN customers c ON c.id = w.customer_id
                   WHERE w.status = 'waiting' AND NOT c.do_not_call
                   ORDER BY w.priority LIMIT 1""").fetchone()
            if not person:
                break
            wid, cid, priority = person
            reason = f"Waiting list priority {priority} filled freed {slot} slot"
            conn.execute(
                """INSERT INTO schedule (customer_id, technician_id, visit_date, slot, status, reason)
                   VALUES (%s, %s, %s, %s, 'tentative', %s)""",
                (cid, tech, date, slot, reason))
            conn.execute("UPDATE waiting_list SET status = 'offered' WHERE id = %s", (wid,))
            log("decision_logs", cid, {"decision": "tentative", "reason": reason})

def decision(state):
    cid = state["customer_id"]
    inputs = list(state.get("inputs", []))
    details = state.get("details")
    human_reason = None

    if state["choice"] == "2":
        outcome, reason = "cancelled", "Customer cancelled, slot freed"
    else:
        slot = read_slot(str((details or {}).get("preferred_slot") or ""))
        if slot is None:
            human_reason = "Time slot unclear"
        elif not move_slot(cid, slot):
            options = free_slots()
            if not options:
                say(f"Sorry, {LABELS[slot]} is full and no other slot is free.")
                human_reason = "No free slot available"
            else:
                say(f"Sorry, {LABELS[slot]} is full. Free slots: {', '.join(LABELS[s] for s in options)}")
                reply = inputs.pop(0) if inputs else ""
                print("CUSTOMER:", reply or "(silent)")
                slot = read_slot(reply)
                words = reply.lower().replace(",", " ").split()
                if slot is None and len(options) == 1 and words and words[0] in ("yes", "haan", "ok", "okay"):
                    slot = options[0]
                if slot not in options or not move_slot(cid, slot):
                    human_reason = "Requested slot full and no alternative chosen"
        if not human_reason:
            set_status(cid, "confirmed")
            say(f"Your visit is booked for {LABELS[slot]}.")
            outcome, reason = "confirmed", f"Details complete, booked in {LABELS[slot]}"

    if not human_reason:
        log("decision_logs", cid, {"decision": outcome, "reason": reason})
    fill_freed_slots()
    return {"inputs": inputs, "human_reason": human_reason}