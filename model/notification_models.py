from dataclasses import dataclass
from typing import Dict, Any
from datetime import datetime


@dataclass
class NotificationEvent:
    id: int
    payload: Dict[str, Any]
    created_at: str
