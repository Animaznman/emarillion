from pydantic import BaseModel, Field
from typing import Optional, Literal


class Weapon(BaseModel):
    type: Literal["weapon"] = "weapon"
    name: str = Field(..., description="Weapon name")
    cost: int = Field(..., ge=0, description="Shop cost")
    accuracy: int = Field(..., description="Accuracy bonus")
    damage: int = Field(..., description="Damage value")
    

class Armor(BaseModel):
    type: Literal["armor"] = "armor"
    name: str = Field(..., description="Armor name")
    cost: int = Field(..., ge=0, description="Shop cost")
    defense: int = Field(..., ge=0, description="Physical defense bonus")
    mdefense: int = Field(..., ge=0, description="Magical defense bonus")
    initiative: int = Field(..., description="Initiative modifier")
    

class Shield(BaseModel):
    type: Literal["shield"] = "shield"
    name: str = Field(..., description="Shield name")
    cost: int = Field(..., ge=0, description="Shop cost")
    defense: int = Field(..., ge=0, description="Physical defense bonus")
    mdefense: int = Field(..., ge=0, description="Magical defense bonus")
    initiative: int = Field(..., description="Initiative modifier")
    

class Accessory(BaseModel):
    type: Literal["accessory"] = "accessory"
    name: str = Field(..., description="Accessory name")
    cost: int = Field(..., ge=0, description="Shop cost")
    description: str = Field(..., description="Effect or flavor text")
    