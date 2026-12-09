"""A tiny decorator-based registry for functions the LLM is allowed to call."""

TOOLS = {}

def tool(name: str, description: str, parameters: dict):
    def decorator(func):
        TOOLS[name] = {
            "function": func,
            "schema": {
                "type": "function",
                "function": {
                    "name": name,
                    "description": description,
                    "parameters": parameters,
                },
            },
        }
        return func
    return decorator

def get_tool_schemas():
    return [item["schema"] for item in TOOLS.values()]

def execute_tool(name: str, arguments: dict):
    """Only registered functions can be executed."""
    if name not in TOOLS:
        return {"error": f"Unknown tool: {name}"}
    try:
        return TOOLS[name]["function"](**arguments)
    except TypeError as exc:
        return {"error": f"Invalid tool arguments: {exc}"}
    except Exception as exc:
        return {"error": f"Tool failed: {exc}"}
