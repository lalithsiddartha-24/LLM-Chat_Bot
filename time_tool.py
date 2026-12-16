
from datetime import datetime
def get_current_time():
    """Get the current time."""
    

    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
time_tool = {
    "type": "function",
    "function": {
        "name": "get_current_time",
        "description": "Get the current time.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
}