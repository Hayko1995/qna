from dataclasses import dataclass, field
from typing import Optional, List, Any


@dataclass
class CreateSessionRequest:
    user_id: Optional[str] = None


@dataclass
class MessageRequest:
    session_id: str
    text: str
    user_id: Optional[str] = None


@dataclass
class SessionResponse:
    session_id: str
    user_id: Optional[str]
    status: str
    created_at: str
    updated_at: str
    history: List[Any] = field(default_factory=list)
