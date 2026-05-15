"""
Combat session models.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class CombatSessionCreate(BaseModel):
    """Schema for creating a new combat session."""

    name: str = Field(..., min_length=1, max_length=100, description="Combat encounter name")
    party_characters: list[str] = Field(
        default_factory=list,
        description="Character IDs in the party",
    )
    adversaries: list[str] = Field(
        default_factory=list,
        description="Adversary IDs in the encounter",
    )
    initiative_order: list[str] = Field(
        default_factory=list,
        description="Order of initiative",
    )
    current_round: int = Field(default=0, ge=0, description="Current round number")
    notes: str = Field(default="", description="GM notes for this combat")


class CombatSession(BaseModel):
    """Full combat session model with metadata."""

    id: str = Field(..., description="Unique combat session ID")
    name: str = Field(..., description="Combat encounter name")
    party_characters: list[str] = Field(default_factory=list, description="Character IDs")
    adversaries: list[str] = Field(default_factory=list, description="Adversary IDs")
    initiative_order: list[str] = Field(default_factory=list, description="Initiative order")
    current_round: int = Field(default=0, description="Current round")
    notes: str = Field(default="", description="GM notes")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
