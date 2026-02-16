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
    get_chat_service,
)
from repository.session_repository import SessionRepository
from services.session_service import SessionService
from services.notification_service import NotificationService
from services.chat_service import ChatService
from model.session_models import CreateSessionRequest, MessageRequest, SessionResponse

router = APIRouter(
    prefix="/sessions",
    tags=["Sessions"],
)


# Endpoints
@router.post("/", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(
    body: CreateSessionRequest,
    service: SessionService = Depends(get_session_service),
):
    session = await service.create_new_session(body.user_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create session",
        )
    return session


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: str,
    service: SessionService = Depends(get_session_service),
):
    session = await service.get_session_details(session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Session not found"
        )
    return session


@router.delete("/{session_id}")
async def delete_session(
    session_id: str,
    service: SessionService = Depends(get_session_service),
):
    session = await service.delete_session(session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Session not found"
        )
    return True
