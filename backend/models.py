# Define the SQLAlchemy ORM models that map directly to database tables

from sqlalchemy import Column, Integer, String, JSON
from .database import Base

class Character(Base):
    __tablename__ = "characters"

    id = Column(Integer, primary_key = True, index = True)
    name = Column(String, index = True)
    level = Column(Integer)
    traits = Column(JSON)
    stats = Column(JSON)
    bonds = Column(JSON)
    classes = Column(JSON)
    spells = Column(JSON)
    equipment = Column(JSON)
    notes = Column(String)

class Adversary(Base):
    __tablename__ = "adversaries"
    id = Column(Integer, primary_key = True)
    name = Column(String)
    traits = Column(JSON)
    stats = Column(JSON)
    species = Column(String)
    attacks = Column(JSON) # offensive abilities like melee and ranged
    spells = Column(JSON)
    abilities = Column(JSON) # properties of the adversary that may affect other values (passives)

class Combat(Base):
    __tablename__ = "combats"
    id = Column(Integer, primary_key = True)
    encounter_notes = Column(String)
    adversaries = Column(JSON)
    characters = Column(JSON)