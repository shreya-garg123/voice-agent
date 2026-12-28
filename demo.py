from data import TOMORROW
from db import mongo, pg

print("=== SQL: tomorrow's schedule by technician ===")
with pg() as conn:
    for row in conn.execute(
        """SELECT t.name, s.slot, c.name, s.status, s.reason FROM schedule s
           JOIN technicians t ON t.id = s.technician_id
           JOIN customers c ON c.id = s.customer_id
           WHERE s.visit_date = %s AND s.status <> 'cancelled'
           ORDER BY t.name, s.slot""", (TOMORROW,)):
        print(row)

print("\n=== MongoDB: one saved document ===")
print(mongo.extractions.find_one({}, {"_id": 0}))

print("\n=== MongoDB: cases sent to a human ===")
for doc in mongo.decision_logs.find({"decision": "human"}, {"_id": 0, "created_at": 0}):
    print(doc)