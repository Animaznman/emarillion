from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.database import SessionLocal
from backend.models import Adversary as AdversaryModel

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class AdversaryCreate(BaseModel):
    name: str
    species: Optional[str] = None
    traits: Optional[Dict[str, Any]] = None
    stats: Optional[Dict[str, Any]] = None
    attacks: Optional[List[Dict[str, Any]]] = None
    spells: Optional[List[Dict[str, Any]]] = None
    abilities: Optional[List[Dict[str, Any]]] = None


class AdversaryOut(AdversaryCreate):
    id: int


@router.get("/", response_model=List[AdversaryOut])
def list_adversaries(db: Session = Depends(get_db)):
    items = db.query(AdversaryModel).all()
    return items


@router.get("/{item_id}", response_model=AdversaryOut)
def get_adversary(item_id: int, db: Session = Depends(get_db)):
    item = db.query(AdversaryModel).filter(AdversaryModel.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Adversary not found")
    return item


@router.post("/", response_model=AdversaryOut)
def create_adversary(payload: AdversaryCreate, db: Session = Depends(get_db)):
    obj = AdversaryModel(
        name=payload.name,
        species=payload.species,
        traits=payload.traits,
        stats=payload.stats,
        attacks=payload.attacks,
        spells=payload.spells,
        abilities=payload.abilities,
    )
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/{item_id}")
def delete_adversary(item_id: int, db: Session = Depends(get_db)):
    item = db.query(AdversaryModel).filter(AdversaryModel.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Adversary not found")
    db.delete(item)
    db.commit()
    return {"deleted": item_id}
