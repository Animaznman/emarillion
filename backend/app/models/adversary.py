"""
Adversary models for Fabula Ultima enemies.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class AdversaryCreate(BaseModel):
    """Schema for creating a new adversary."""

    name: str = Field(..., min_length=1, max_length=100, description="Adversary name")
    level: int = Field(default=1, ge=1, le=10, description="Adversary level")
    hit_points: int = Field(default=10, ge=0, description="Hit points")
    defense: int = Field(default=0, ge=0, description="Defense value")
    might: int = Field(default=1, ge=0, description="Might stat")
    dexterity: int = Field(default=1, ge=0, description="Dexterity stat")
    insight: int = Field(default=1, ge=0, description="Insight stat")
    willpower: int = Field(default=1, ge=0, description="Willpower stat")
    attacks: list[dict] = Field(default_factory=list, description="Attack definitions")
    abilities: list[dict] = Field(default_factory=list, description="Special abilities")
    weaknesses: list[str] = Field(default_factory=list, description="Known weaknesses")
    description: str = Field(default="", description="Flavor description")
    notes: str = Field(default="", description="GM notes")


class AdversaryReference(BaseModel):
    """Pre-baked adversary reference entry."""

    id: str = Field(..., description="Reference ID")
    name: str = Field(..., description="Adversary name")
    level: int = Field(..., description="Adversary level")
    description: str = Field(..., description="Brief description")
    template: dict = Field(default_factory=dict, description="Full stat block template")


class Adversary(AdversaryCreate):
    """Full adversary model with metadata."""

    id: str = Field(..., description="Unique adversary ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
