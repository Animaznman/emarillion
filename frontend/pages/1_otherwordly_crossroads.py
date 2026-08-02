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

st.set_page_config(page_title="Otherwordly Crossroads", page_icon="🧙", layout="wide")
st.title("🧙 Otherwordly Crossroads")
st.markdown("""
<style>
    .st-key-inc_HP button, .st-key-inc_MP button, .st-key-inc_IP button {
        background-color: #2d7a2d !important;
        border-color: #2d7a2d !important;
        color: white !important;
    }
    .st-key-dec_HP button, .st-key-dec_MP button, .st-key-dec_IP button {
        background-color: #a62828 !important;
        border-color: #a62828 !important;
        color: white !important;
    }
</style>
""", unsafe_allow_html=True)

# --- Defaults & constants -----------------------------------------------
DIE_OPTIONS = ["d6", "d8", "d10", "d12"]
DIE_TO_RANK = {"d6": 1, "d8": 2, "d10": 3, "d12": 4}
RANK_TO_DIE = {v: k for k, v in DIE_TO_RANK.items()}

def die_size(die: str) -> int:
    return int(die[1:]) if isinstance(die, str) and die.startswith("d") else 0

# Affinity definitions (display name pairs and saved keys)
AFFINITY_OPTIONS = ["vulnerability", "normal", "resistance", "immunity", "absorption"]
AFFINITIES = [
	("physical", "Physical ⚔️"),
	("air", "Air 🍃"),
	("bolt", "Bolt ⚡"),
	("dark", "Dark 🌑"),
	("earth", "Earth 🌏"),
	("fire", "Fire 🔥"),
	("ice", "Ice ❄️"),
	("light", "Light ☀️"),
	("poison", "Poison ☠️"),
]

DEFAULTS = {
	"name": "",
	"level": 5,
	"fabula": 3,
	"exp": 0,
	"zenit": 0,
	"description": "",
	"attributes": {"Might": 1, "Dexterity": 1, "Insight": 1, "Willpower": 1},
	"max_hp": 35,
	"current_hp": 35,
	"max_mp": 35,
	"current_mp": 35,
	"max_ip": 6,
	"current_ip": 6,
}

def compute_max_hp(level: int, might_die: str) -> int:
    return level + 5 * die_size(might_die)

def compute_max_mp(level: int, will_die: str) -> int:
    return level + 5 * die_size(will_die)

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
st.session_state.setdefault("defense", die_size(st.session_state["attributes_die"].get("Dexterity", "d6")))
st.session_state.setdefault("magic_defense", die_size(st.session_state["attributes_die"].get("Insight", "d6")))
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
st.session_state.setdefault("_bond_name", "")
st.session_state.setdefault("_new_note", "")
st.session_state.setdefault("pending_overwrite", False)
st.session_state.setdefault("confirm_overwrite", False)
st.session_state.setdefault("edit_character_id", None)
st.session_state.setdefault("edit_character_loaded", False)
st.session_state.setdefault("affinity", {k: "normal" for k, _ in AFFINITIES})


def load_character_for_edit() -> None:
	if not st.session_state.get("edit_character_id") or st.session_state.get("edit_character_loaded"):
		return

	db = SessionLocal()
	try:
		char = db.get(ORMCharacter, st.session_state["edit_character_id"])
		if not char:
			return

		st.session_state["name"] = char.name
		st.session_state["level"] = int(char.level or DEFAULTS["level"])
		traits = char.traits or {}
		st.session_state["description"] = traits.get("description", "")
		st.session_state["traits"] = {
			"Identity": traits.get("identity", ""),
			"Theme": traits.get("theme", ""),
			"Origin": traits.get("origin", ""),
		}

		stats = char.stats or {}
		loaded_attrs = stats.get("attributes", {})
		st.session_state["attributes_die"] = {
			attr: RANK_TO_DIE.get(loaded_attrs.get(attr, DEFAULTS["attributes"][attr]), "d6")
			for attr in ["Might", "Dexterity", "Insight", "Willpower"]
		}
		statistics = stats.get("statistics", {})
		st.session_state["current_hp"] = int(statistics.get("current_hp", DEFAULTS["current_hp"]))
		st.session_state["max_hp"] = int(statistics.get("max_hp", DEFAULTS["max_hp"]))
		st.session_state["current_mp"] = int(statistics.get("current_mp", DEFAULTS["current_mp"]))
		st.session_state["max_mp"] = int(statistics.get("max_mp", DEFAULTS["max_mp"]))
		st.session_state["current_ip"] = int(statistics.get("current_ip", DEFAULTS["current_ip"]))
		st.session_state["max_ip"] = int(statistics.get("max_ip", DEFAULTS["max_ip"]))

		# load affinities if present (backwards compatible with 'affinities')
		saved_aff = stats.get("affinity") or stats.get("affinities") or {}
		if isinstance(saved_aff, dict):
			st.session_state["affinity"] = {k: saved_aff.get(k, "normal") for k, _ in AFFINITIES}

		bonds = []
		for name, choices in (char.bonds or {}).items():
			bonds.append({"name": name, "choice": ";".join(choices)})
		st.session_state["bonds"] = bonds
		st.session_state["classes_assigned"] = char.classes or {}
		st.session_state["spells"] = list((char.spells or {}).keys())
		st.session_state["equipment"] = list((char.equipment or {}).keys())
		st.session_state["notes"] = list(char.notes or [])
		st.session_state["edit_character_loaded"] = True
	finally:
		db.close()


load_character_for_edit()


def update_derived_hp_mp() -> None:
	level = int(st.session_state.get("level", 5))
	might_die = st.session_state["attributes_die"].get("Might", "d6")
	will_die = st.session_state["attributes_die"].get("Willpower", "d6")
	dex_die = st.session_state["attributes_die"].get("Dexterity", "d6")
	ins_die = st.session_state["attributes_die"].get("Insight", "d6")

	max_hp = compute_max_hp(level, might_die)
	max_mp = compute_max_mp(level, will_die)

	st.session_state["max_hp"] = max_hp
	st.session_state["max_mp"] = max_mp
	st.session_state["current_hp"] = min(int(st.session_state.get("current_hp", max_hp)), max_hp)
	st.session_state["current_mp"] = min(int(st.session_state.get("current_mp", max_mp)), max_mp)

	# Placeholder defence values based off attribute die sizes
	st.session_state["defense"] = die_size(dex_die)
	st.session_state["magic_defense"] = die_size(ins_die)

update_derived_hp_mp()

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


def _add_bond_callback():
	name = st.session_state.get("_bond_name", "").strip()
	if not name:
		return
	choice = f"{st.session_state.get('_bond1', 'Admiration')};{st.session_state.get('_bond2', 'Loyalty')};{st.session_state.get('_bond3', 'Affection')}"
	st.session_state["bonds"].append({"name": name, "choice": choice})
	# clear the widget via session state inside callback (safe)
	st.session_state["_bond_name"] = ""


def _add_note_callback():
	note = st.session_state.get("_new_note", "").strip()
	if not note:
		return
	st.session_state.setdefault("notes", []).append(note)
	st.session_state["_new_note"] = ""


def _confirm_overwrite_callback():
	st.session_state["confirm_overwrite"] = True
	# call save; this will detect confirm_overwrite and replace
	save_character()


def _cancel_overwrite_callback():
	st.session_state["pending_overwrite"] = False
	st.session_state["confirm_overwrite"] = False


def ensure_db_columns(db):
	"""Ensure optional columns exist in the characters table (uid, notes)."""
	try:
		res = db.execute("PRAGMA table_info('characters')")
		cols = [r[1] for r in res.fetchall()]
	except Exception:
		cols = []

	import uuid as _uuid

	if "uid" not in cols:
		try:
			db.execute("ALTER TABLE characters ADD COLUMN uid TEXT")
			db.commit()
			# populate existing rows with uuids
			ids = db.execute("SELECT id FROM characters").fetchall()
			for row in ids:
				db.execute("UPDATE characters SET uid = ? WHERE id = ?", (_uuid.uuid4().hex, row[0]))
			db.commit()
		except Exception:
			db.rollback()

	if "notes" not in cols:
		try:
			db.execute("ALTER TABLE characters ADD COLUMN notes TEXT")
			db.commit()
		except Exception:
			db.rollback()

def ensure_db_columns_engine():
    conn = engine.raw_connection()
    try:
        cur = conn.cursor()
        cur.execute("PRAGMA table_info('characters')")
        cols = [r[1] for r in cur.fetchall()]

        import uuid as _uuid

        if "uid" not in cols:
            cur.execute("ALTER TABLE characters ADD COLUMN uid TEXT")
            conn.commit()
            cur.execute("SELECT id FROM characters")
            for (row_id,) in cur.fetchall():
                cur.execute(
                    "UPDATE characters SET uid = ? WHERE id = ?",
                    (_uuid.uuid4().hex, row_id),
                )
            conn.commit()

        if "notes" not in cols:
            cur.execute("ALTER TABLE characters ADD COLUMN notes TEXT")
            conn.commit()
    finally:
        cur.close()
        conn.close()

def save_character():
	ensure_db_columns_engine()
	db = SessionLocal()
	# ensure optional columns exist before any ORM queries
	ensure_db_columns(db)
	name = st.session_state.get("name", "").strip()
	if not name:
		st.error("Name is required")
		return

	# build traits JSON (include description)
	traits_json = {
		"description": st.session_state.get("description", ""),
		"identity": st.session_state.get("traits", {}).get("Identity", ""),
		"theme": st.session_state.get("traits", {}).get("Theme", ""),
		"origin": st.session_state.get("traits", {}).get("Origin", ""),
	}

	# ensure derived HP/MP are current before saving
	update_derived_hp_mp()

	stats_json = {
		"attributes": {k: DIE_TO_RANK[v] for k, v in st.session_state.get("attributes_die", {}).items()},
		"statistics": {
			"current_hp": int(st.session_state.get("current_hp", 0)),
			"max_hp": int(st.session_state.get("max_hp", 0)),
			"current_mp": int(st.session_state.get("current_mp", 0)),
			"max_mp": int(st.session_state.get("max_mp", 0)),
			"current_ip": int(st.session_state.get("current_ip", 0)),
			"max_ip": int(st.session_state.get("max_ip", 0)),
			"defense": int(st.session_state.get("defense", 0)),
			"magic_defense": int(st.session_state.get("magic_defense", 0)),
		},
	}

	# persist affinities under stats -> affinity
	stats_json["affinity"] = st.session_state.get("affinity", {k: "normal" for k, _ in AFFINITIES})

	# bonds as dict: name -> [choices]
	bonds_json = {}
	for b in st.session_state.get("bonds", []):
		bname = b.get("name")
		choices = b.get("choice", "").split(";") if b.get("choice") else []
		bonds_json[bname] = choices

	# classes, spells, equipment mapping
	classes_json = st.session_state.get("classes_assigned", {}) or {}
	spells_json = {s: 1 for s in st.session_state.get("spells", [])}
	equipment_json = {e: 1 for e in st.session_state.get("equipment", [])}
	notes_json = list(st.session_state.get("notes", []))
	edit_id = st.session_state.get("edit_character_id")

	try:
		if edit_id:
			char = db.get(ORMCharacter, edit_id)
			if not char:
				st.error("Could not load the character to edit.")
				return
			duplicate = (
				db.query(ORMCharacter)
				.filter(ORMCharacter.name == name, ORMCharacter.id != edit_id)
				.first()
			)
			if duplicate and not st.session_state.get("confirm_overwrite", False):
				st.warning(f"A character named '{name}' already exists. Confirm overwrite to proceed.")
				st.session_state["pending_overwrite"] = True
				return
			if duplicate and st.session_state.get("confirm_overwrite", False):
				db.delete(duplicate)
			char.name = name
			char.level = int(st.session_state.get("level", 5))
			char.traits = traits_json
			char.stats = stats_json
			char.bonds = bonds_json
			char.classes = classes_json
			char.spells = spells_json
			char.equipment = equipment_json
			char.notes = notes_json
			db.commit()
			uid_display = getattr(char, 'uid', None)
			if uid_display:
				st.success(f"Updated character '{char.name}' (db id={char.id}, uid={uid_display})")
			else:
				st.success(f"Updated character '{char.name}' (db id={char.id})")
		else:
			existing = db.query(ORMCharacter).filter(ORMCharacter.name == name).first()
			if existing and not st.session_state.get("confirm_overwrite", False):
				# prompt user to confirm
				st.warning(f"A character named '{name}' already exists. Confirm overwrite to proceed.")
				st.session_state["pending_overwrite"] = True
				return
			if existing and st.session_state.get("confirm_overwrite", False):
				db.delete(existing)
			char = ORMCharacter(
				name=name,
				level=int(st.session_state.get("level", 5)),
				traits=traits_json,
				stats=stats_json,
				bonds=bonds_json,
				classes=classes_json,
				spells=spells_json,
				equipment=equipment_json,
				notes=notes_json,
			)
			db.add(char)
			db.commit()
			uid_display = getattr(char, 'uid', None)
			if uid_display:
				st.success(f"Saved character '{char.name}' (db id={char.id}, uid={uid_display})")
			else:
				st.success(f"Saved character '{char.name}' (db id={char.id})")
			st.session_state["edit_character_id"] = char.id
			st.session_state["edit_character_loaded"] = True
		# reset overwrite flags
		st.session_state["pending_overwrite"] = False
		st.session_state["confirm_overwrite"] = False

	except Exception as e:
		# try light migration for missing notes column
		db.rollback()
		msg = str(e)
		if "no such column: notes" in msg or "has no column named notes" in msg:
			# attempt simple ALTER TABLE to add notes as TEXT
			try:
				raw = db.execute("ALTER TABLE characters ADD COLUMN notes TEXT")
				db.commit()
				# try save again once
				char = ORMCharacter(
					name=name,
					level=int(st.session_state.get("level", 5)),
					traits=traits_json,
					stats=stats_json,
					bonds=bonds_json,
					classes=classes_json,
					spells=spells_json,
					equipment=equipment_json,
					notes=notes_json,
				)
				db.add(char)
				db.commit()
				uid_display = getattr(char, 'uid', None)
				if uid_display:
					st.success(f"Saved character '{char.name}' (db id={char.id}, uid={uid_display}) after migrating notes column")
				else:
					st.success(f"Saved character '{char.name}' (db id={char.id}) after migrating notes column")
			except Exception as e2:
				st.error(f"Failed to migrate DB or save character: {e2}")
		else:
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
	# three optional aspects: Admiration / Inferiority / Neither, Loyalty / Mistrust / Neither, Affection / Hatred / Neither
	b_col1, b_col2, b_col3 = st.columns(3)
	opt1 = b_col1.radio("Admiration / Inferiority / Neither", ("Admiration", "Inferiority", "Neither"), key="_bond1")
	opt2 = b_col2.radio("Loyalty / Mistrust / Neither", ("Loyalty", "Mistrust", "Neither"), key="_bond2")
	opt3 = b_col3.radio("Affection / Hatred / Neither", ("Affection", "Hatred", "Neither"), key="_bond3")
	# use callback to safely modify session_state of the text_input widget
	st.button("Add Bond", on_click=_add_bond_callback)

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
	for idx, attr in enumerate(["Might", "Dexterity", "Insight", "Willpower"]):
		with cols[idx]:
			selection = st.select_slider(attr, options=DIE_OPTIONS, value=st.session_state["attributes_die"].get(attr, "d6"), key=f"attr_{attr}")
			st.session_state["attributes_die"][attr] = selection
			st.caption(f"Value: {selection}")
			if attr in ("Might", "Willpower"):
				update_derived_hp_mp()

	st.markdown("---")
	st.subheader("Affinities")
	st.write("Set each affinity from Vulnerability to Absorption.")
	for aff_key, label in AFFINITIES:
		row = st.columns([2, 8])
		row[0].markdown(f"**{label}**")
		current = st.session_state.get("affinity", {}).get(aff_key, "normal")
		val = row[1].select_slider(
			"",
			options=AFFINITY_OPTIONS,
			value=current,
			key=f"affinity_{aff_key}",
		)
		st.session_state.setdefault("affinity", {})[aff_key] = val

	st.markdown("---")
	st.subheader("Statistics")
	for label, cur_key, max_key in (("HP", "current_hp", "max_hp"), ("MP", "current_mp", "max_mp"), ("IP", "current_ip", "max_ip")):
		row = st.columns([2, 2, 1, 1, 1])
		row[0].write(label)
		row[1].write(f"{st.session_state[cur_key]} / {st.session_state[max_key]}")
		delta = row[2].number_input(f"Change {label}", min_value=0, value=1, key=f"delta_{label}")
		if row[3].button("Increase", key=f"inc_{label}"):
			st.session_state[cur_key] = min(st.session_state[max_key], st.session_state[cur_key] + int(delta))
		if row[4].button("Decrease", key=f"dec_{label}"):
			st.session_state[cur_key] = max(0, st.session_state[cur_key] - int(delta))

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
	st.button("Add Note", on_click=_add_note_callback)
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

	# if we prompted for overwrite, show confirm/cancel
	if st.session_state.get("pending_overwrite", False):
		st.warning("Existing character found. Confirm overwrite to proceed.")
		c1, c2 = st.columns(2)
		c1.button("Confirm Overwrite", on_click=_confirm_overwrite_callback)
		c2.button("Cancel", on_click=_cancel_overwrite_callback)
with right:
	st.subheader("Preview")
	update_derived_hp_mp()
	preview = {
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
	}
	st.json(preview)

