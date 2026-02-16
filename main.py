#!/usr/bin/env python3
"""
Unified Car Scraper + Watermark Removal API

Main entry point for the FastAPI application.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from router.health_router import router as health_router
from router.session_router import router as session_router
from router.notification_router import router as notification_router
from router.chat_router import router as chat_router
from core.config import init_db_lifecycle

# Initialize FastAPI
app = FastAPI(
    title="QnA",
    description="Scrapes car listings and removes watermarks",
    version="0.0.1",
    docs_url="/docs",
)

# Initialize Database Lifecycle
init_db_lifecycle(app)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(health_router)
app.include_router(session_router)
app.include_router(notification_router)
app.include_router(chat_router)
