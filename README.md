# Flight Booking Agent

A small single-agent flight search application demonstrating:
- Planning
- Tool calling
- Tool execution and observation
- Reflection and corrective feedback
- FastAPI endpoint

The flight data is mock data stored in `data/flights.json`. This project does not connect to airlines and does not issue real tickets.

## 1. Setup

Python 3.10+ recommended.

```bash
python -m venv .venv
```




## 2. Run

From the project root:

```bash
uvicorn main:app --reload
```

Open http://127.0.0.1:8000/docs and use `POST /chat`.

Example request:
```json
{
  "message": "Find flights from Bengaluru to Delhi on 2026-12-05 below 6000 rupees"
}
```

## 3. Project structure

```text
flight_booking_agent/
├── main.py
├── agent/
│   ├── agent.py
│   ├── planner.py
│   └── reflection.py
├── tools/
│   ├── registry.py
│   └── flight_tools.py
├── data/
│   └── flights.json
├── requirements.txt
├── .env.example
└── README.md
```

## 4. Where the patterns are implemented

- Planning: `agent/planner.py`
- Tool definition and decorator: `tools/registry.py`
- Actual tools: `tools/flight_tools.py`
- Tool dispatch: `tools/registry.py`
- Agent loop and observation: `agent/agent.py`
- Reflection: `agent/reflection.py`
- API/UI testing endpoint: `main.py`

## 5. Important limitations

- The JSON data is fictional and only covers a few dates and routes.
- Dates must correspond to records in the JSON file.
- This is flight search plus flight-detail/availability lookup, not real booking.
- Reflection is an LLM-based evaluator; it is not a guarantee of correctness.
- For real bookings, add passenger-data validation, explicit confirmation, payment handling, secure persistence, concurrency control and an actual airline/provider integration.
