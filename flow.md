```mermaid

graph TD

&#x20; A\[Call customer] -->|1 confirm or 3 reschedule| D\[Detail agent]

&#x20; A -->|2 cancel| S\[Decision agent]

&#x20; A -->|wrong key or no answer| A

&#x20; A -->|retries over, urgent, opt-out| H\[Human handoff]

&#x20; D -->|details clear| S

&#x20; D -->|urgent, unclear, unknown question| H

&#x20; D -->|cancel| S

&#x20; S -->|booked or slot freed| W\[Schedule and waiting list]

&#x20; S -->|slot not resolved| H

```



