"""
Character models for Fabula Ultima PC.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class CharacterCreate(BaseModel):
    """Schema for creating a new character."""

    name: str = Field(..., min_length=1, max_length=100, description="Character name")
    class_name: str = Field(..., description="Character class (e.g., Knight, Sage, Trickster)")
    level: int = Field(default=1, ge=1, le=10, description="Character level")
    stats: dict[str, int] = Field(
        default_factory=lambda: {"Might": 1, "Agility": 1, "Intellect": 1, "Willpower": 1},
        description="Core stats",
    )
    hit_points: int = Field(default=10, ge=0, description="Current hit points")
    max_hit_points: int = Field(default=10, ge=0, description="Maximum hit points")
    karma: int = Field(default=3, ge=0, description="Karma pool")
    equipment: list[str] = Field(default_factory=list, description="Equipment list")
    spells: list[str] = Field(default_factory=list, description="Known spells")
    background: str = Field(default="", description="Character background")
    notes: str = Field(default="", description="Additional notes")


class CharacterUpdate(BaseModel):
    """Schema for updating an existing character."""

    name: Optional[str] = Field(None, min_length=1, max_length=100)
    class_name: Optional[str] = None
    level: Optional[int] = Field(None, ge=1, le=10)
    stats: Optional[dict[str, int]] = None
    hit_points: Optional[int] = Field(None, ge=0)
    max_hit_points: Optional[int] = Field(None, ge=0)
    karma: Optional[int] = Field(None, ge=0)
    equipment: Optional[list[str]] = None
    spells: Optional[list[str]] = None
    background: Optional[str] = None
    notes: Optional[str] = None


class Character(CharacterCreate):
    """Full character model with metadata."""

    id: str = Field(..., description="Unique character ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
