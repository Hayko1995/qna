from datetime import datetime
import json

# --- Time Tool ---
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

# --- RAG Tool ---
RAG_TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "search_knowledge_base",
        "description": "Search the company's internal knowledge base (policies, code of conduct, etc.) for relevant information. Use this when the user asks about internal rules, procedures, or policies.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query to find relevant documents.",
                }
            },
            "required": ["query"],
        },
    },
}

# --- Exported Lists ---

TOOLS = [TIME_TOOL_SCHEMA, RAG_TOOL_SCHEMA]
AVAILABLE_TOOLS = {"get_current_time": get_current_time}
