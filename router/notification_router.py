from fastapi import APIRouter, Depends, HTTPException, status, Request, Response
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any
import asyncio
import json

from core.database import Database
from core.dependencies import (
    get_db,
    get_session_repository,
    get_session_service,
    get_notification_service,
)
from repository.session_repository import SessionRepository
from services.session_service import SessionService
from services.notification_service import NotificationService
from model.session_models import CreateSessionRequest, MessageRequest, SessionResponse

router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"],
)


@router.get("/updates", response_model=Dict[str, Any])
async def get_updates(
    last_event_id: Optional[int] = None,
    notification_service: NotificationService = Depends(get_notification_service),
):
    events = await notification_service.get_events(after_id=last_event_id)
    return {"events": events}


@router.post("/updates", status_code=status.HTTP_201_CREATED)
async def create_update(
    payload: Dict[str, Any],
    notification_service: NotificationService = Depends(get_notification_service),
):
    event = await notification_service.add_event(payload)
    return {"event_id": event.id}
