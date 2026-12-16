import json

from calculator import calculation, calculation_tool
from time_tool import get_current_time, time_tool
from add_note import add_note, note_tool
# To add a tool: put its schema in TOOLS and its function in TOOL_FUNCTIONS.
TOOLS = [calculation_tool, time_tool, note_tool]
TOOL_FUNCTIONS = {"calculation": calculation, "get_current_time": get_current_time, "add_note": add_note}


def run_tool(tool_call):
    """Run the tool the model asked for and return its result as a message."""
    try:
        args = json.loads(tool_call.function.arguments)
        print("TOOL CALLED:", args)
        result = TOOL_FUNCTIONS[tool_call.function.name](**args)
    except (ValueError, TypeError, KeyError) as e:
        # Send the error to the model so it can explain it instead of crashing.
        result = f"Error: {e}"

    return {
        "role": "tool",
        "tool_call_id": tool_call.id,
        "content": str(result),
    }
