from db import pg
from graph import graph

CALLS = [
    ("Case 1: presses 7", 1, ["7", "7", "7"]),
    ("Case 2: no answer", 2, ["", ""]),
    ("Case 3: not home", 3, ["1", "Actually, I will not be home", "cancel"]),
    ("Case 4: after lunch", 4, ["3", "Microwave is not heating", "Near metro gate 2",
                                "Come sometime after lunch, maybe", "yes"]),
    ("Case 5: slot full", 7, ["3", "Fridge is not cooling", "Near City Park",
                              "10 to 12", "4 to 6"]),
    ("Case 6: burning smell", 5, ["1", "There is a burning smell from the AC"]),
    ("Case 7: unknown cost", 6, ["1", "Geyser not heating. How much will the repair cost?",
                                 "Near park", "12 to 2"]),
    ("Case 8: do not call", 8, ["1", "Do not call me again"]),
    ("Other: FAQ answered", 9, ["1", "Washing machine not spinning. Is there a warranty on repairs?",
                                "Near school", "4 to 6"]),
    ("Other: cancels", 10, ["2"]),
    ("Repeat call to Case 8 customer", 8, ["1"]),
]

def call_customer(label, cid, inputs):
    print(f"\n--- {label} (customer {cid}) ---")
    with pg() as conn:
        blocked = conn.execute(
            "SELECT do_not_call FROM customers WHERE id = %s", (cid,)).fetchone()[0]
    if blocked:
        print("SKIPPED: customer asked not to be called")
        return
    graph.invoke({"customer_id": cid, "inputs": inputs}, config={"run_name": label})

for item in CALLS:
    call_customer(*item)