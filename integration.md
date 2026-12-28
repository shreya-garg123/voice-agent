\# Integration Design (Proposed)



```mermaid

graph LR

&#x20; B\[Booking platform] -->|webhooks: booking created or cancelled| Q\[Queue]

&#x20; Q --> V\[Voice agent service]

&#x20; V <-->|call and status webhook| T\[Twilio or Exotel]

&#x20; V -->|REST APIs| B

&#x20; V --> P\[(PostgreSQL)]

&#x20; V --> M\[(MongoDB)]

&#x20; V --> H\[Human dashboard]

```



\## APIs



\- `GET /visits?date=` fetches tomorrow's visits.

\- `PATCH /visits/{id}` updates status and slot.

\- `POST /handoffs` creates a human task with a reason.



\## Webhooks



`booking.created`, `booking.cancelled` and `call.status`, each with a verified signature and unique event ID.



\## Tables



The existing `customers`, `visits`, `technicians` and `schedule`, plus `waiting\_list`, `call\_responses`, `handoffs` and `processed\_events`.



\## Failure Handling



| Failure | Handling |

|---|---|

| Duplicate webhook | Ignore an event ID already processed |

| Booking API down | Retry with increasing delay, then a failed-jobs queue |

| Slot already taken | Unique constraint; return 409 and offer another slot |

| LLM down | Keep keypad confirmation, send details to a human |

| No answer | Retry once, then human; keep the visit |



