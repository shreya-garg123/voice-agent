\# Repair Visit Voice Agent (text simulation)



LangGraph agents confirm visits, collect details and build the schedule.



\## Setup



1\. `python -m venv venv` and activate it

2\. `pip install langgraph langchain langchain-google-genai langsmith "psycopg\[binary]" pymongo pydantic python-dotenv`

3\. Create `.env` with DATABASE\_URL, MONGODB\_URI, GOOGLE\_API\_KEY, GEMINI\_MODEL, LANGSMITH\_TRACING=true, LANGSMITH\_API\_KEY, LANGSMITH\_PROJECT

4\. `python seed.py` (resets data), `python run.py`, `python demo.py`



\## Why two databases



\- PostgreSQL: customers, visits, technicians, waiting list, responses, schedule. These are related and need strict rules. A unique index stops double booking.

\- MongoDB: transcripts, extracted JSON, decision logs. Their shape can vary.



\## Design choices



The LLM reads replies; Python rules make bookings. Doubtful cases go to a human.



\## Limitations



No real telephony, keyword safety checks can misfire, and waiting-list bookings stay tentative until someone confirms them.


## LangSmith Traces

- Successful run (Case 4: after lunch):
  https://aws.smith.langchain.com/public/9b864cc4-8139-40a6-b99e-f7ae2e3c0c36/r/01a2bcc2-6673-74e0-bd59-53bce47813b4?start_time=2026-12-28T13%3A06%3A26.546629Z


- **Failed run (intentionally created using wrong model):**  
  https://aws.smith.langchain.com/public/bcc37f5e-98b2-42b0-b210-785226f107f2/r/01a2bccb-4d2c-75ea-8d8f-2ee27d894927?start_time=2026-12-28T13%3A16%3A09.890753Z

The failed trace demonstrates Gemini model failure (`GoogleModelNotFoundError`) and fallback to human handoff.

