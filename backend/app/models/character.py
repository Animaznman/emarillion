"""
Character models for Fabula Ultima PC.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from .equipment import *

class CharacterCreate(BaseModel):
    """Schema for creating a new character."""

    name: str = Field(..., min_length=1, max_length=100, description="Character name")
    level: int = Field(default=5, ge=5, le=60, description="Character level")
    description: str = Field(..., min_length=0, max_length=144, description="Description of the character")
    fabula: int = Field(default=3, ge=0, description="Fabula points")
    exp: int = Field(default=0, ge=0, le=10, description= "Experience points")
    zenit: int = Field(default=0, ge=0, description="How much zenit (currency) you have")
    traits: dict[str, str] = Field(..., description="Descriptions for Identity, Theme, and Origin")
    bonds: dict[str, str] = Field(..., description="Person bonded with and the types of bond(s)")
    classes: dict[str, int] = Field(..., default_factory = dict, description="Mapping of class name -> level (e.g., Arcanist 2, Dark Blade 3, Fury 1)")
    attributes: dict[str, int] = Field(
        default_factory=lambda: {"Might": 1, "Dexterity": 1, "Insight": 1, "Willpower": 1},
        description="Core stats",
    )
    current_hp: int = Field(default=35, ge=0, description="Current hit points")
    max_hp: int = Field(default=35, ge=35, description="Maximum hit points")
    current_mp: int = Field(default=35, ge=0, description="Current mind points")
    max_mp: int = Field(default=35, ge=35, description="Maximum mind points")
    current_ip: int = Field(default=6, ge=0, description="Current inventory points")
    max_ip: int = Field(default=6, ge=0, description="Maximum inventory points")
    equipment: list[Weapon | Armor | Shield | Accessory] = Field(
        default_factory=list,
        description="Equipment list"
    )
    spells: list[str] = Field(default_factory=list, description="Known spells")
    notes: str = Field(default="", description="Additional notes")


class CharacterUpdate(BaseModel):
    """Schema for updating an existing character."""

    name: Optional[str] = Field(None, min_length=1, max_length=100)
    level: Optional[int] = Field(None, ge=5, le=60)
    description: Optional[str] = Field(None, min_length=0, max_length=144)
    fabula: Optional[int] = Field(None, ge=0)
    exp: Optional[int] = Field(None, ge=0, le=10)
    zenit: Optional[int] = Field(None, ge=0)

    traits: Optional[dict[str, str]] = None
    bonds: Optional[dict[str, str]] = None
    classes: Optional[dict[str, int]] = None
    attributes: Optional[dict[str, int]] = None

    current_hp: Optional[int] = Field(None, ge=0)
    max_hp: Optional[int] = Field(None, ge=0)
    current_mp: Optional[int] = Field(None, ge=0)
    max_mp: Optional[int] = Field(None, ge=0)
    current_ip: Optional[int] = Field(None, ge=0)
    max_ip: Optional[int] = Field(None, ge=0)

    equipment: Optional[list[Weapon | Armor | Shield | Accessory]] = None
    spells: Optional[list[str]] = None
    notes: Optional[str] = None


class Character(CharacterCreate):
    """Full character model with metadata."""

    id: str = Field(..., description="Unique character ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
