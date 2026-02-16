from fastapi import APIRouter, Depends, HTTPException, status, Request, Response
from typing import Dict
from core.dependencies import get_chat_service
from services.chat_service import ChatService
from model.session_models import MessageRequest

router = APIRouter(
    prefix="/chats",
    tags=["Chats"],
)


@router.post("/", response_model=Dict[str, str])
async def send_message(
    body: MessageRequest,
    service: ChatService = Depends(get_chat_service),
):
    response = await service.process_chat_message(body.session_id, body.text)
    if not response:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found",
        )
    return {"answer": response}
