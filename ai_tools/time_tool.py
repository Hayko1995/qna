from datetime import datetime
import json


def get_current_time(**kwargs):
    """Returns the current time in ISO format."""
    return datetime.now().isoformat()


TIME_TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_current_time",
        "description": "Get the current time",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
}

TOOLS = [TIME_TOOL_SCHEMA]
AVAILABLE_TOOLS = {"get_current_time": get_current_time}
