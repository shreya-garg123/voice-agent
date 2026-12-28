"""Mock data only. Phone numbers are fake, never dial them."""
from datetime import date, timedelta

TOMORROW = (date.today() + timedelta(days=1)).isoformat()
SLOTS = ["10-12", "12-14", "14-16", "16-18"]  # 3 technicians x 4 slots = 12 places

TECHNICIANS = [
    {"id": 1, "name": "Ravi"},
    {"id": 2, "name": "Imran"},
    {"id": 3, "name": "Suresh"},
]

# (visit_id, customer, phone, appliance, technician_id, slot)
# 10-12 and 12-14 are full, so test case 5 (slot full) can happen.
_VISITS = [
    (1, "Amit", "+910000000001", "AC", 1, "10-12"),
    (2, "Neha", "+910000000002", "Fridge", 2, "10-12"),
    (3, "Rahul", "+910000000003", "Washing machine", 3, "10-12"),
    (4, "Priya", "+910000000004", "Microwave", 1, "12-14"),
    (5, "Karan", "+910000000005", "AC", 2, "12-14"),
    (6, "Sana", "+910000000006", "Geyser", 3, "12-14"),
    (7, "Vikas", "+910000000007", "Fridge", 1, "14-16"),
    (8, "Pooja", "+910000000008", "TV", 2, "14-16"),
    (9, "Arjun", "+910000000009", "Washing machine", 1, "16-18"),
    (10, "Meena", "+910000000010", "AC", 2, "16-18"),
]
VISITS = [
    dict(zip(("id", "customer", "phone", "appliance", "technician_id", "slot"), v),
         date=TOMORROW)
    for v in _VISITS
]

# Lower priority number is served first
WAITING_LIST = [
    {"id": 1, "customer": "Deepak", "phone": "+910000000011", "appliance": "Fridge", "priority": 1},
    {"id": 2, "customer": "Farah", "phone": "+910000000012", "appliance": "AC", "priority": 2},
    {"id": 3, "customer": "Gaurav", "phone": "+910000000013", "appliance": "Geyser", "priority": 3},
    {"id": 4, "customer": "Isha", "phone": "+910000000014", "appliance": "TV", "priority": 4},
]