from dataclasses import dataclass
from typing import Optional


@dataclass
class ChatRequest:
    user_id: str
    session_id: str
    message: str


@dataclass
class ChatResponse:
    user_id: str
    session_id: str
    message: str
