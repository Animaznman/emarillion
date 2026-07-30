"""
Emarillion - Character Builder
Full Character Builder UI (Phase 1): Information, Stats, Classes,
Equipment, Spells, Notes. Saves to the local SQLite DB via SQLAlchemy.
"""

import sys
from pathlib import Path
from typing import Dict

import streamlit as st

# Ensure project root is on path so backend imports work when Streamlit runs
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from backend.database import SessionLocal, engine, Base
from backend.models import Character as ORMCharacter

# Ensure DB tables exist
Base.metadata.create_all(bind=engine)

st.set_page_config(page_title="Character Builder", page_icon="🧙", layout="wide")
st.title("🧙 Character Builder")

# --- Defaults & constants -----------------------------------------------
DIE_OPTIONS = ["d6", "d8", "d10", "d12"]
DIE_TO_RANK = {"d6": 1, "d8": 2, "d10": 3, "d12": 4}
RANK_TO_DIE = {v: k for k, v in DIE_TO_RANK.items()}

DEFAULTS = {
	"name": "",
	"level": 5,
	"fabula": 3,
	"exp": 0,
	"zenit": 0,
	"description": "",
	"attributes": {"Might": 1, "Agility": 1, "Intellect": 1, "Willpower": 1},
	"max_hp": 35,
	"current_hp": 35,
	"max_mp": 35,
	"current_mp": 35,
	"max_ip": 6,
	"current_ip": 6,
}

CLASSES = [
	"Arcanist",
	"Chimerist",
	"Darkblade",
	"Elementalist",
	"Entropist",
	"Fury",
	"Guardian",
	"Loremaster",
	"Orator",
	"Rogue",
	"Sharpshooter",
	"Spiritist",
	"Tinkerer",
	"Wayferer",
	"Weaponmaster",
]

WEAPONS = ["sword", "bow", "wand", "pistol"]
SPELLS = ["light", "heal", "ice bolt"]


# --- Session state init -------------------------------------------------
st.session_state.setdefault("name", DEFAULTS["name"])
st.session_state.setdefault("level", DEFAULTS["level"]) 
st.session_state.setdefault("fabula", DEFAULTS["fabula"]) 
st.session_state.setdefault("exp", DEFAULTS["exp"]) 
st.session_state.setdefault("zenit", DEFAULTS["zenit"]) 
st.session_state.setdefault("description", DEFAULTS["description"]) 
st.session_state.setdefault("traits", {"Identity": "", "Theme": "", "Origin": ""})
st.session_state.setdefault("attributes_die", {k: RANK_TO_DIE[v] for k, v in DEFAULTS["attributes"].items()})
st.session_state.setdefault("current_hp", DEFAULTS["current_hp"]) 
st.session_state.setdefault("max_hp", DEFAULTS["max_hp"]) 
st.session_state.setdefault("current_mp", DEFAULTS["current_mp"]) 
st.session_state.setdefault("max_mp", DEFAULTS["max_mp"]) 
st.session_state.setdefault("current_ip", DEFAULTS["current_ip"]) 
st.session_state.setdefault("max_ip", DEFAULTS["max_ip"]) 
st.session_state.setdefault("bonds", [])
st.session_state.setdefault("classes_assigned", {})
st.session_state.setdefault("equipment", [])
st.session_state.setdefault("spells", [])
st.session_state.setdefault("notes", [])


# --- Helper functions ---------------------------------------------------
def add_bond(name: str, choice: str) -> None:
	if not name:
		return
	st.session_state["bonds"].append({"name": name, "choice": choice})


def remove_bond(idx: int) -> None:
	try:
		st.session_state["bonds"].pop(idx)
	except Exception:
		pass


def save_character():
	db = SessionLocal()
	try:
		char = ORMCharacter(
			name=st.session_state["name"],
			level=int(st.session_state["level"]),
			traits=st.session_state["traits"],
			stats={
				"attributes": {k: DIE_TO_RANK[v] for k, v in st.session_state["attributes_die"].items()},
				"current_hp": int(st.session_state["current_hp"]),
				"max_hp": int(st.session_state["max_hp"]),
				"current_mp": int(st.session_state["current_mp"]),
				"max_mp": int(st.session_state["max_mp"]),
				"current_ip": int(st.session_state["current_ip"]),
				"max_ip": int(st.session_state["max_ip"]),
			},
			bonds=st.session_state["bonds"],
			classes=st.session_state["classes_assigned"],
			spells=st.session_state["spells"],
			equipment=st.session_state["equipment"],
			notes="\n".join(st.session_state["notes"]),
		)
		db.add(char)
		db.commit()
		st.success(f"Saved character '{char.name}' (id={char.id})")
	except Exception as e:
		db.rollback()
		st.error(f"Failed to save character: {e}")
	finally:
		db.close()


# --- UI: Tabs -----------------------------------------------------------
tabs = st.tabs(["Information", "Stats", "Classes", "Equipment", "Spells", "Notes"])

# Information tab
with tabs[0]:
	st.header("Information")
	left, right = st.columns([3, 1])
	with left:
		st.session_state["name"] = st.text_input("Name", value=st.session_state["name"]) 
		st.session_state["description"] = st.text_area("Description", value=st.session_state["description"], max_chars=144)
	with right:
		st.session_state["level"] = st.number_input("Level", min_value=5, max_value=60, value=int(st.session_state["level"]))
		st.session_state["fabula"] = st.number_input("Fabula", min_value=0, value=int(st.session_state["fabula"]))
		st.session_state["zenit"] = st.number_input("Zenit", min_value=0, value=int(st.session_state["zenit"]))

	st.subheader("Traits")
	t1, t2, t3 = st.columns(3)
	st.session_state["traits"]["Identity"] = t1.text_input("Identity", value=st.session_state["traits"].get("Identity", ""))
	st.session_state["traits"]["Theme"] = t2.text_input("Theme", value=st.session_state["traits"].get("Theme", ""))
	st.session_state["traits"]["Origin"] = t3.text_input("Origin", value=st.session_state["traits"].get("Origin", ""))

	st.subheader("Bonds")
	b_name = st.text_input("Bond: Person name", key="_bond_name")
	# three xor pairs: Admiration xor Inferiority, Loyalty xor Mistrust, Affection xor Hatred
	b_col1, b_col2, b_col3 = st.columns(3)
	opt1 = b_col1.radio("Admiration / Inferiority", ("Admiration", "Inferiority"), key="_bond1")
	opt2 = b_col2.radio("Loyalty / Mistrust", ("Loyalty", "Mistrust"), key="_bond2")
	opt3 = b_col3.radio("Affection / Hatred", ("Affection", "Hatred"), key="_bond3")
	if st.button("Add Bond"):
		choice = f"{opt1};{opt2};{opt3}"
		add_bond(b_name.strip(), choice)
		st.session_state["_bond_name"] = ""

	if st.session_state["bonds"]:
		for i, b in enumerate(list(st.session_state["bonds"])):
			cols = st.columns([6, 1])
			cols[0].write(f"**{b.get('name')}** — {b.get('choice')}")
			if cols[1].button("Remove", key=f"remove_bond_{i}"):
				remove_bond(i)

# Stats tab
with tabs[1]:
	st.header("Stats")
	st.subheader("Attributes")
	cols = st.columns(4)
	for idx, attr in enumerate(["Might", "Agility", "Intellect", "Willpower"]):
		with cols[idx]:
			selection = st.select_slider(attr, options=DIE_OPTIONS, value=st.session_state["attributes_die"].get(attr, "d6"), key=f"attr_{attr}")
			st.session_state["attributes_die"][attr] = selection
			st.caption(f"Value: {selection}")

	st.markdown("---")
	st.subheader("Statistics")
	for label, cur_key, max_key in (("HP", "current_hp", "max_hp"), ("MP", "current_mp", "max_mp"), ("IP", "current_ip", "max_ip")):
		row = st.columns([2, 2, 1, 1])
		row[0].write(label)
		row[1].write(f"{st.session_state[cur_key]} / {st.session_state[max_key]}")
		delta = row[2].number_input(f"Change {label}", min_value=0, value=1, key=f"delta_{label}")
		if row[3].button(f"- {label}", key=f"dec_{label}"):
			st.session_state[cur_key] = max(0, st.session_state[cur_key] - int(delta))
		if row[3].button(f"+ {label}", key=f"inc_{label}"):
			st.session_state[cur_key] = min(st.session_state[max_key], st.session_state[cur_key] + int(delta))

# Classes tab
with tabs[2]:
	st.header("Classes")
	cls = st.selectbox("Pick a class to add", CLASSES)
	lvl = st.number_input("Level", min_value=1, max_value=60, value=1, key="new_class_level")
	if st.button("Add Class"):
		st.session_state["classes_assigned"][cls] = int(lvl)
	if st.session_state["classes_assigned"]:
		for cname, clev in list(st.session_state["classes_assigned"].items()):
			c1, c2 = st.columns([6, 1])
			c1.write(f"**{cname}** — Level {clev}")
			if c2.button("Remove", key=f"remove_cls_{cname}"):
				del st.session_state["classes_assigned"][cname]

# Equipment tab
with tabs[3]:
	st.header("Equipment")
	wep = st.selectbox("Add weapon", WEAPONS)
	if st.button("Add Weapon"):
		if wep not in st.session_state["equipment"]:
			st.session_state["equipment"].append(wep)
	st.subheader("Current Equipment")
	for i, it in enumerate(st.session_state["equipment"]):
		c1, c2 = st.columns([8, 1])
		c1.write(f"{i+1}. {it}")
		if c2.button("Remove", key=f"remove_equip_{i}"):
			st.session_state["equipment"].pop(i)

# Spells tab
with tabs[4]:
	st.header("Spells")
	sp = st.selectbox("Add spell", SPELLS)
	if st.button("Add Spell"):
		if sp not in st.session_state["spells"]:
			st.session_state["spells"].append(sp)
	st.subheader("Known Spells")
	for i, s in enumerate(st.session_state["spells"]):
		c1, c2 = st.columns([8, 1])
		c1.write(f"{i+1}. {s}")
		if c2.button("Remove", key=f"remove_spell_{i}"):
			st.session_state["spells"].pop(i)

# Notes tab
with tabs[5]:
	st.header("Notes")
	new_note = st.text_input("New note", key="_new_note")
	if st.button("Add Note"):
		if new_note.strip():
			st.session_state["notes"].append(new_note.strip())
			st.session_state["_new_note"] = ""
	for i, n in enumerate(st.session_state["notes"]):
		c1, c2 = st.columns([8, 1])
		c1.write(f"{i+1}. {n}")
		if c2.button("Remove", key=f"remove_note_{i}"):
			st.session_state["notes"].pop(i)


# Save / preview
st.markdown("---")
left, right = st.columns([1, 3])
with left:
	if st.button("Save Character"):
		if not st.session_state["name"]:
			st.error("Name is required")
		else:
			save_character()
with right:
	st.subheader("Preview")
	st.json({
		"name": st.session_state["name"],
		"level": st.session_state["level"],
		"fabula": st.session_state["fabula"],
		"traits": st.session_state["traits"],
		"attributes": {k: DIE_TO_RANK[v] for k, v in st.session_state["attributes_die"].items()},
		"hp": {"current": st.session_state["current_hp"], "max": st.session_state["max_hp"]},
		"mp": {"current": st.session_state["current_mp"], "max": st.session_state["max_mp"]},
		"ip": {"current": st.session_state["current_ip"], "max": st.session_state["max_ip"]},
		"bonds": st.session_state["bonds"],
		"classes": st.session_state["classes_assigned"],
		"equipment": st.session_state["equipment"],
		"spells": st.session_state["spells"],
		"notes": st.session_state["notes"],
	})

