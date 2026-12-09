from groq import Groq
import json

def reflect(client: Groq, model: str, user_request: str, observations: list) -> dict:
    """Evaluate factual tool results against the user's request."""
    response = client.chat.completions.create(
        model=model,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a strict quality evaluator for a flight search agent. "
                    "Compare the original user request with the tool observations. "
                    "Do not invent facts and do not relax user constraints. "
                    "Return JSON with exactly these keys: satisfied (boolean), "
                    "reason (string), retry_instruction (string). "
                    "Set satisfied true only if the observations support a valid answer. "
                    "If no matching flights exist, that can still be a valid completed "
                    "search: the agent should honestly report no results. Do not ask the "
                    "agent to keep retrying an identical search."
                ),
            },
            {
                "role": "user",
                "content": (
                    "Original request:\n" + user_request +
                    "\n\nTool observations:\n" +
                    json.dumps(observations, ensure_ascii=False)
                ),
            },
        ],
    )
    content = response.choices[0].message.content or "{}"
    try:
        data = json.loads(content)
        return {
            "satisfied": bool(data.get("satisfied", False)),
            "reason": str(data.get("reason", "")),
            "retry_instruction": str(data.get("retry_instruction", "")),
        }
    except json.JSONDecodeError:
        return {
            "satisfied": False,
            "reason": "Reflection returned invalid JSON.",
            "retry_instruction": "Review the tool results and provide an honest response.",
        }
