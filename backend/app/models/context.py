"""
Story context models for Ema (the AI agent).
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ContextCreate(BaseModel):
    """Schema for storing a new story context entry."""

    session_id: str = Field(..., min_length=1, description="Session identifier")
    text: str = Field(..., min_length=1, description="Transcribed text or story note")
    entry_type: str = Field(
        default="narrative",
        description="Type: narrative, combat_declared, player_action, gm_note",
    )


class ContextUpdate(BaseModel):
    """Schema for updating an existing context entry."""

    text: Optional[str] = None
    entry_type: Optional[str] = None
    notes: Optional[str] = None


class StoryContext(BaseModel):
    """Full story context entry."""

    id: str = Field(..., description="Unique context entry ID")
    session_id: str = Field(..., description="Session identifier")
    text: str = Field(..., description="Story text")
    entry_type: str = Field(..., description="Entry type")
    notes: str = Field(default="", description="Additional notes")
    created_at: datetime = Field(..., description="Creation timestamp")
