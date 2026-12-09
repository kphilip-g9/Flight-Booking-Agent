from datetime import date
from groq import Groq

def create_plan(client: Groq, model: str, user_request: str) -> str:
    today = date.today().isoformat()
    response = client.chat.completions.create(
        model=model,
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are the planning component of a flight-search agent. "
                    f"Today's date is {today}. Understand the request and produce a short "
                    "numbered plan. Identify origin, destination, date, budget, time and "
                    "cabin constraints. Do not invent missing details. If origin, destination "
                    "or travel date is missing, say that clarification is required. "
                    "Do not claim to have searched flights."
                ),
            },
            {"role": "user", "content": user_request},
        ],
    )
    return response.choices[0].message.content or "No plan was generated."
