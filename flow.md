```mermaid

graph TD

  A[Call customer] -->|1 confirm or 3 reschedule| D[Detail agent]
  A -->|2 cancel| S[Decision agent]
  A -->|wrong key or no answer| A
  A -->|retries over, urgent, opt-out| H[Human handoff]
  D -->|details clear| S
  D -->|urgent, unclear, unknown question| H
  D -->|cancel| S
  S -->|booked or slot freed| W[Schedule and waiting list]
  S -->|slot not resolved| H
```

