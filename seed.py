from pathlib import Path

from data import TECHNICIANS, TOMORROW, VISITS, WAITING_LIST
from db import log, mongo, pg

with pg() as conn:
    conn.execute(Path("schema.sql").read_text())
    for t in TECHNICIANS:
        conn.execute("INSERT INTO technicians VALUES (%s, %s)", (t["id"], t["name"]))
    for v in VISITS:
        conn.execute("INSERT INTO customers VALUES (%s, %s, %s)",
                     (v["id"], v["customer"], v["phone"]))
        conn.execute("INSERT INTO visits VALUES (%s, %s, %s, %s)",
                     (v["id"], v["id"], v["appliance"], v["date"]))
        conn.execute(
            """INSERT INTO schedule (customer_id, technician_id, visit_date, slot)
               VALUES (%s, %s, %s, %s)""",
            (v["id"], v["technician_id"], v["date"], v["slot"]))
    for w in WAITING_LIST:
        cid = 10 + w["id"]
        conn.execute("INSERT INTO customers VALUES (%s, %s, %s)",
                     (cid, w["customer"], w["phone"]))
        conn.execute("INSERT INTO waiting_list VALUES (%s, %s, %s, %s)",
                     (w["id"], cid, w["appliance"], w["priority"]))

# Required SQL query: tomorrow's schedule by technician
with pg() as conn:
    rows = conn.execute(
        """SELECT t.name, s.slot, c.name, s.status
           FROM schedule s
           JOIN technicians t ON t.id = s.technician_id
           JOIN customers c ON c.id = s.customer_id
           WHERE s.visit_date = %s AND s.status <> 'cancelled'
           ORDER BY t.name, s.slot""", (TOMORROW,)).fetchall()
    for row in rows:
        print(row)
    print("Full slot booking returns:",
          book_slot_result if False else None) if False else None

# Sample Mongo document and the required query
for name in ("transcripts", "extractions", "decision_logs"):
    mongo[name].drop()
