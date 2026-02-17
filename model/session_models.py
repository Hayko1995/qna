from dataclasses import dataclass, field
from typing import Optional, List, Any


@dataclass
class CreateSessionRequest:
    user_id: str


@dataclass
class MessageRequest:
    session_id: str
    text: str
    user_id: str


@dataclass
class SessionResponse:
    session_id: str
    user_id: str
    status: str
    created_at: str
    updated_at: str
    history: List[Any] = field(default_factory=list)
