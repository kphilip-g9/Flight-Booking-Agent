import os
import json
from groq import Groq
from dotenv import load_dotenv

from agent.planner import create_plan
from agent.reflection import reflect
from tools.registry import get_tool_schemas, execute_tool
# Importing this module runs the @tool decorators and registers the functions.
import tools.flight_tools  # noqa: F401

load_dotenv()

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
MAX_ITERATIONS = 5

SYSTEM_PROMPT = """
You are a helpful flight-search assistant using a small mock flight database.

Rules:
- Use search_flights for flight searches. Do not invent flight options, prices,
  flight IDs, seat counts, timings or availability.
- Required search fields are source city, destination city and travel date.
- If one of these is missing, ask the user a concise clarification question;
  do not guess.
- Convert relative dates such as 'tomorrow' using today's date supplied in the
  planning context. Use YYYY-MM-DD for the tool.
- Pass explicit budget and time constraints to the search tool when possible.
- Only describe flights returned by tools.
- The database is mock data. Never claim that a real airline reservation or
  ticket has been made.
- If no flights match, say so clearly. You may suggest that the user relax a
  constraint, but never silently change it.
- Present results clearly with flight ID, airline, departure/arrival, price,
  stops and available seats.
"""

def run_agent(user_request: str) -> dict:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is missing. Add it to your .env file.")

    client = Groq(api_key=api_key)
    plan = create_plan(client, MODEL, user_request)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "system",
            "content": "Planning notes for this request:\n" + plan,
        },
        {"role": "user", "content": user_request},
    ]

    observations = []
    reflection_result = None

    for iteration in range(MAX_ITERATIONS):
        response = client.chat.completions.create(
            model=MODEL,
            temperature=0,
            messages=messages,
            tools=get_tool_schemas(),
            tool_choice="auto",
        )
        assistant_message = response.choices[0].message

        if not assistant_message.tool_calls:
            return {
                "plan": plan,
                "observations": observations,
                "reflection": reflection_result,
                "response": assistant_message.content or "I couldn't generate a response.",
                "iterations": iteration + 1,
            }

        messages.append(assistant_message.model_dump(exclude_none=True))

        for call in assistant_message.tool_calls:
            try:
                arguments = json.loads(call.function.arguments or "{}")
            except json.JSONDecodeError:
                arguments = {}

            result = execute_tool(call.function.name, arguments)
            observation = {
                "tool": call.function.name,
                "arguments": arguments,
                "result": result,
            }
            observations.append(observation)

            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": json.dumps(result, ensure_ascii=False),
            })

        # Reflection happens after the tool observation. It evaluates the
        # results and provides corrective feedback for the next LLM turn.
        reflection_result = reflect(client, MODEL, user_request, observations)

        messages.append({
            "role": "system",
            "content": (
                "Reflection evaluation:\n" +
                json.dumps(reflection_result, ensure_ascii=False) +
                "\nUse this evaluation. Do not violate the user's constraints. "
                "If more useful tool work is possible, do it; otherwise answer honestly."
            ),
        })

    # Ask for a final answer after the iteration limit, without allowing more tools.
    final = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        messages=messages + [{
            "role": "system",
            "content": "Stop calling tools. Give the best honest answer from the observations.",
        }],
        tool_choice="none",
    )
    return {
        "plan": plan,
        "observations": observations,
        "reflection": reflection_result,
        "response": final.choices[0].message.content or "The search limit was reached.",
        "iterations": MAX_ITERATIONS,
    }
