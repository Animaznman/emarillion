"""
Emarillion - Adversary Builder
Build an enemy Adversary in accordance with the Fabula Ultima rules.
"""

import sys
from pathlib import Path
from typing import Any

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from backend.database import SessionLocal, engine, Base
from backend.models import Adversary as ORMAdversary

Base.metadata.create_all(bind=engine)

st.set_page_config(page_title="Transdimensional Actualizer", page_icon="👹", layout="wide")
st.title("👹 Transdimensional Actualizer")
st.markdown("Build a custom adversary template with species rules, derived stats, attacks, and a JSON preview.")

# --- Constants ---------------------------------------------------------
DIE_OPTIONS = ["d6", "d8", "d10", "d12"]
DIE_TO_RANK = {"d6": 1, "d8": 2, "d10": 3, "d12": 4}

# Affinity definitions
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

SPECIES = [
    "beast",
    "construct",
    "demon",
    "elemental",
    "humanoid",
    "monster",
    "plant",
    "undead",
]

DISTRIBUTIONS = {
    "Jack of all trades": ["d8", "d8", "d8", "d8"],
    "Specialized": ["d10", "d10", "d6", "d6"],
    "Standard": ["d10", "d8", "d8", "d6"],
    "Super specialized": ["d12", "d8", "d6", "d6"],
}

CORE_ATTRIBUTES = ["Might", "Dexterity", "Insight", "Willpower"]
EXTRA_ATTRIBUTES = []
ALL_ATTRIBUTES = CORE_ATTRIBUTES

SPECIES_RULES = {
    "beast": {
        "starting_skills": 4,
        "notes": "Beasts cannot acquire the Use Equipment Skill.",
        "immunities": [],
        "resistances": [],
        "vulnerabilities": [],
    },
    "construct": {
        "starting_skills": 2,
        "notes": "Constructs are immune to poison and poisoned status, and resistant to earth.",
        "immunities": ["poison"],
        "resistances": ["earth"],
        "vulnerabilities": [],
    },
    "demon": {
        "starting_skills": 3,
        "notes": "Demons are resistant to two damage types of your choice.",
        "immunities": [],
        "resistances": ["two chosen damage types"],
        "vulnerabilities": [],
    },
    "elemental": {
        "starting_skills": 2,
        "notes": "Elementals are immune to poison and one additional chosen damage type, and immune to poisoned.",
        "immunities": ["poison", "one chosen damage type"],
        "resistances": [],
        "vulnerabilities": [],
    },
    "humanoid": {
        "starting_skills": 3,
        "notes": "Humanoids always gain the Use Equipment Skill for free.",
        "immunities": [],
        "resistances": [],
        "vulnerabilities": [],
    },
    "monster": {
        "starting_skills": 4,
        "notes": "Monsters have no additional special rules.",
        "immunities": [],
        "resistances": [],
        "vulnerabilities": [],
    },
    "plant": {
        "starting_skills": 3,
        "notes": "Plants are immune to dazed, shaken, and enraged, and vulnerable to one chosen damage type.",
        "immunities": ["dazed", "shaken", "enraged"],
        "resistances": [],
        "vulnerabilities": ["air or bolt or fire or ice"],
    },
    "undead": {
        "starting_skills": 2,
        "notes": "Undead are immune to dark, poison, poisoned, and vulnerable to light. Healing effects may instead harm them at half value.",
        "immunities": ["dark", "poison", "poisoned"],
        "resistances": [],
        "vulnerabilities": ["light"],
    },
}

DEFAULTS = {
    "name": "",
    "level": 5,
    "species": "beast",
    "description": "",
    "attribute_upgrades": {20: "Might", 40: "Might", 60: "Might"},
    "attacks": [],
    "spells": [],
    "damage_affinities": [],
    "confirm_overwrite": False,
    "pending_overwrite": False,
    "edit_adversary_id": None,
    "edit_adversary_loaded": False,
    "_attack_name": "",
    "_attack_type": "melee",
    "_attack_accuracy_attr1": "Might",
    "_attack_accuracy_attr2": "Might",
    "_attack_affinity": "physical",
    "_attack_damage_mode": "Fixed",
    "_attack_damage": 5,
    "_attack_note": "",
    "_new_spell": "",
}

# --- Session state init -------------------------------------------------
for key, value in DEFAULTS.items():
    st.session_state.setdefault(key, value)

st.session_state.setdefault("attributes_die", {attr: "d6" for attr in ALL_ATTRIBUTES})
st.session_state.setdefault("affinity", {k: "normal" for k, _ in AFFINITIES})


def die_size(die: str) -> int:
    return int(die[1:]) if isinstance(die, str) and die.startswith("d") else 0


def next_die(die: str) -> str:
    if die not in DIE_OPTIONS:
        return "d6"
    idx = DIE_OPTIONS.index(die)
    return DIE_OPTIONS[min(idx + 1, len(DIE_OPTIONS) - 1)]


def build_base_attribute_die() -> dict[str, str]:
    return {
        attr: st.session_state["attributes_die"].get(attr, "d6")
        for attr in CORE_ATTRIBUTES
    }


def apply_level_upgrades(base: dict[str, str]) -> dict[str, str]:
    effective = base.copy()
    level = int(st.session_state.get("level", 5))
    for threshold in (20, 40, 60):
        if level >= threshold:
            attribute = st.session_state["attribute_upgrades"].get(threshold, "Might")
            effective[attribute] = next_die(effective.get(attribute, "d6"))
    return effective


def compute_secondary_stats(attributes: dict[str, str]) -> dict[str, Any]:
    level = int(st.session_state.get("level", 5))
    initiative = die_size(attributes["Dexterity"]) + die_size(attributes["Insight"])
    max_hp = level * 2 + 5 * die_size(attributes["Might"])
    max_mp = level + 5 * die_size(attributes["Willpower"])
    defense = die_size(attributes["Dexterity"])
    magic_defense = die_size(attributes["Insight"])
    accuracy_bonus = level // 10
    damage_bonus = 0
    if level >= 60:
        damage_bonus = 15
    elif level >= 40:
        damage_bonus = 10
    elif level >= 20:
        damage_bonus = 5

    return {
        "initiative": initiative,
        "max_hp": max_hp,
        "current_hp": max_hp,
        "max_mp": max_mp,
        "current_mp": max_mp,
        "defense": defense,
        "magic_defense": magic_defense,
        "accuracy_bonus": accuracy_bonus,
        "damage_bonus": damage_bonus,
        "skill_count": SPECIES_RULES[st.session_state["species"]]["starting_skills"] + (level // 10),
    }


def update_adversary_stats() -> None:
    base = build_base_attribute_die()
    effective = apply_level_upgrades(base)
    st.session_state["attributes_die"] = effective
    stats = compute_secondary_stats(effective)
    st.session_state["secondary_stats"] = stats


update_adversary_stats()


def _add_attack_callback() -> None:
    name = st.session_state.get("_attack_name", "").strip()
    if not name:
        return
    attr1 = st.session_state.get("_attack_accuracy_attr1", "Might")
    attr2 = st.session_state.get("_attack_accuracy_attr2", "Might")
    damage_mode = st.session_state.get("_attack_damage_mode", "Fixed")
    damage_value = int(st.session_state.get("_attack_damage", 5)) if damage_mode == "Fixed" else 0
    st.session_state["attacks"].append(
        {
            "name": name,
            "type": st.session_state.get("_attack_type", "melee"),
            "accuracy": f"{attr1} + {attr2}",
            "accuracy_attributes": [attr1, attr2],
            "damage_mode": damage_mode,
            "damage": damage_value,
            "affinity": st.session_state.get("_attack_affinity", "physical"),
            "note": st.session_state.get("_attack_note", ""),
        }
    )
    st.session_state["_attack_name"] = ""
    st.session_state["_attack_note"] = ""
    st.session_state["_attack_damage"] = 5


def remove_attack(idx: int) -> None:
    try:
        st.session_state["attacks"].pop(idx)
    except Exception:
        pass


def _add_spell_callback() -> None:
    spell = st.session_state.get("_new_spell", "").strip()
    if not spell:
        return
    if spell not in st.session_state["spells"]:
        st.session_state["spells"].append(spell)
    st.session_state["_new_spell"] = ""


def _confirm_overwrite_callback() -> None:
    st.session_state["confirm_overwrite"] = True
    save_adversary()


def _cancel_overwrite_callback() -> None:
    st.session_state["pending_overwrite"] = False
    st.session_state["confirm_overwrite"] = False


def load_adversary_for_edit() -> None:
    if not st.session_state.get("edit_adversary_id") or st.session_state.get("edit_adversary_loaded"):
        return

    db = SessionLocal()
    try:
        adv = db.get(ORMAdversary, st.session_state["edit_adversary_id"])
        if not adv:
            return

        st.session_state["name"] = adv.name
        st.session_state["level"] = int((adv.stats or {}).get("secondary", {}).get("level", DEFAULTS["level"]))
        st.session_state["species"] = adv.species or DEFAULTS["species"]
        st.session_state["description"] = (adv.traits or {}).get("description", "")
        st.session_state["attributes_die"] = {**{attr: "d6" for attr in ALL_ATTRIBUTES}, **(adv.stats or {}).get("attributes", {})}
        attacks_raw = list(adv.attacks or [])
        cleaned_attacks = []
        for attack in attacks_raw:
            if isinstance(attack, dict):
                attack.setdefault("affinity", "physical")
                cleaned_attacks.append(attack)
            else:
                cleaned_attacks.append(attack)
        st.session_state["attacks"] = cleaned_attacks
        st.session_state["spells"] = list(adv.spells or [])
        # load affinities saved previously either under 'affinity' or legacy 'affinities'
        adv_stats = adv.stats or {}
        saved_aff = adv_stats.get("affinity") or adv_stats.get("affinities") or {}
        if isinstance(saved_aff, dict):
            st.session_state["affinity"] = {k: saved_aff.get(k, "normal") for k, _ in AFFINITIES}
        st.session_state["attribute_upgrades"] = st.session_state.get("attribute_upgrades", DEFAULTS["attribute_upgrades"])
        st.session_state["edit_adversary_loaded"] = True
    finally:
        db.close()


load_adversary_for_edit()


def build_preview() -> dict[str, Any]:
    update_adversary_stats()
    return {
        "name": st.session_state["name"],
        "level": st.session_state["level"],
        "species": st.session_state["species"],
        "description": st.session_state["description"],
        "attributes": st.session_state["attributes_die"],
        "secondary_stats": st.session_state["secondary_stats"],
        "skills": {"count": st.session_state["secondary_stats"]["skill_count"]},
        "attacks": st.session_state["attacks"],
        "spells": st.session_state["spells"],
        "affinity": st.session_state.get("affinity", {}),
        "species_rules": SPECIES_RULES[st.session_state["species"]]["notes"],
    }



def save_adversary() -> None:
    update_adversary_stats()

    name = st.session_state.get("name", "").strip()
    if not name:
        st.error("Name is required")
        return

    db = SessionLocal()
    try:
        edit_id = st.session_state.get("edit_adversary_id")
        duplicate = (
            db.query(ORMAdversary)
            .filter(ORMAdversary.name == name, ORMAdversary.id != edit_id)
            .first()
        )
        if duplicate and not st.session_state.get("confirm_overwrite", False):
            st.warning(f"An adversary named '{name}' already exists. Confirm overwrite to proceed.")
            st.session_state["pending_overwrite"] = True
            return

        if duplicate and st.session_state.get("confirm_overwrite", False):
            db.delete(duplicate)

        traits_json = {
            "description": st.session_state.get("description", ""),
            "species": st.session_state.get("species", ""),
        }
        stats_json = {
            "attributes": st.session_state["attributes_die"],
            "secondary": {
                **st.session_state["secondary_stats"],
                "level": int(st.session_state.get("level", 5)),
            },
            "skill_count": st.session_state["secondary_stats"]["skill_count"],
            "affinity": st.session_state.get("affinity", {}),
        }
        attacks_json = st.session_state.get("attacks", [])
        spells_json = st.session_state.get("spells", [])
        abilities_json = [
            SPECIES_RULES[st.session_state["species"]]["notes"],
            f"Accuracy bonus: +{st.session_state['secondary_stats']['accuracy_bonus']}",
            f"Damage bonus: +{st.session_state['secondary_stats']['damage_bonus']}",
        ]

        if edit_id:
            adversary = db.get(ORMAdversary, edit_id)
            if not adversary:
                st.error("Could not update adversary; record not found.")
                return
            adversary.name = name
            adversary.species = st.session_state.get("species", "")
            adversary.traits = traits_json
            adversary.stats = stats_json
            adversary.attacks = attacks_json
            adversary.spells = spells_json
            adversary.abilities = abilities_json
            db.commit()
            st.success(f"Updated adversary '{name}' as level {st.session_state['level']} {st.session_state['species']}")
        else:
            adversary = ORMAdversary(
                name=name,
                species=st.session_state.get("species", ""),
                traits=traits_json,
                stats=stats_json,
                attacks=attacks_json,
                spells=spells_json,
                abilities=abilities_json,
            )
            db.add(adversary)
            db.commit()
            st.success(f"Saved adversary '{name}' as level {st.session_state['level']} {st.session_state['species']}")
            st.session_state["edit_adversary_id"] = adversary.id
            st.session_state["edit_adversary_loaded"] = True

        st.session_state["pending_overwrite"] = False
        st.session_state["confirm_overwrite"] = False
    except Exception as exc:
        db.rollback()
        st.error(f"Failed to save adversary: {exc}")
    finally:
        db.close()


tabs = st.tabs(["Information", "Attributes", "Attacks", "Skills", "Stats"])

with tabs[0]:
    st.header("Information")
    st.session_state["name"] = st.text_input("Name", value=st.session_state["name"])
    st.session_state["level"] = st.number_input("Level", min_value=5, max_value=60, value=int(st.session_state["level"]))
    st.session_state["species"] = st.selectbox("Species", SPECIES, index=SPECIES.index(st.session_state["species"]))
    st.session_state["description"] = st.text_area("Description", value=st.session_state["description"], max_chars=144)
    rules = SPECIES_RULES[st.session_state["species"]]
    st.markdown("---")
    st.subheader("Species Rules")
    st.write(rules["notes"])
    if rules["immunities"]:
        st.write("**Immunities:**", ", ".join(rules["immunities"]))
    if rules["resistances"]:
        st.write("**Resistances:**", ", ".join(rules["resistances"]))
    if rules["vulnerabilities"]:
        st.write("**Vulnerabilities:**", ", ".join(rules["vulnerabilities"]))

with tabs[1]:
    st.header("Attributes")
    cols = st.columns([3, 1])
    with cols[0]:
        for attr in CORE_ATTRIBUTES:
            st.session_state["attributes_die"][attr] = st.select_slider(
                attr,
                options=DIE_OPTIONS,
                value=st.session_state["attributes_die"].get(attr, "d6"),
                key=f"attr_{attr}",
            )
    with cols[1]:
        st.markdown("**Recommended distribution presets**")
        st.write("- Jack of all trades: d8, d8, d8, d8")
        st.write("- Specialized: d10, d10, d6, d6")
        st.write("- Standard: d10, d8, d8, d6")
        st.write("- Super specialized: d12, d8, d6, d6")
        st.caption("Choose which attribute gets which die size using the sliders.")

    update_adversary_stats()
    stats = st.session_state["attributes_die"]
    cols = st.columns(2)
    for idx, attr in enumerate(ALL_ATTRIBUTES):
        with cols[idx % 2]:
            st.write(f"**{attr}**: {stats[attr]}")

    st.markdown("---")
    st.subheader("Progression Upgrades")
    for milestone in (20, 40, 60):
        if st.session_state["level"] >= milestone:
            st.session_state["attribute_upgrades"][milestone] = st.selectbox(
                f"Level {milestone} upgrade",
                ALL_ATTRIBUTES,
                index=ALL_ATTRIBUTES.index(st.session_state["attribute_upgrades"].get(milestone, "Might")),
                key=f"upgrade_{milestone}",
            )
        else:
            st.write(f"Level {milestone} upgrade available once level reaches {milestone}.")
    update_adversary_stats()

with tabs[2]:
    st.header("Attacks")
    st.session_state["_attack_name"] = st.text_input("Attack name", value=st.session_state["_attack_name"])
    row1, row2 = st.columns(2)
    with row1:
        st.session_state["_attack_type"] = st.selectbox("Type", ["melee", "ranged"], index=["melee", "ranged"].index(st.session_state["_attack_type"]))
    with row2:
        st.session_state["_attack_damage_mode"] = st.selectbox(
            "Damage mode",
            ["Fixed", "High Roll"],
            index=["Fixed", "High Roll"].index(st.session_state["_attack_damage_mode"]),
            key="attack_damage_mode",
        )

    affinity_col = st.columns(1)[0]
    with affinity_col:
        st.session_state["_attack_affinity"] = st.selectbox(
            "Attack affinity",
            [a for a, _ in AFFINITIES],
            index=[a for a, _ in AFFINITIES].index(st.session_state["_attack_affinity"]),
            key="attack_affinity",
        )

    acc_col1, acc_col2 = st.columns(2)
    with acc_col1:
        st.session_state["_attack_accuracy_attr1"] = st.selectbox(
            "Accuracy attribute 1",
            CORE_ATTRIBUTES,
            index=CORE_ATTRIBUTES.index(st.session_state["_attack_accuracy_attr1"]),
            key="attack_acc_attr1",
        )
    with acc_col2:
        st.session_state["_attack_accuracy_attr2"] = st.selectbox(
            "Accuracy attribute 2",
            CORE_ATTRIBUTES,
            index=CORE_ATTRIBUTES.index(st.session_state["_attack_accuracy_attr2"]),
            key="attack_acc_attr2",
        )

    row3, row4 = st.columns(2)
    with row3:
        if st.session_state["_attack_damage_mode"] == "Fixed":
            st.session_state["_attack_damage"] = st.number_input("Damage", min_value=0, value=int(st.session_state["_attack_damage"]), step=1)
        else:
            st.write("High Roll uses the higher of the two accuracy attributes' die rolls.")
    with row4:
        st.session_state["_attack_note"] = st.text_input("Notes", value=st.session_state["_attack_note"])
    st.button("Add Attack", on_click=_add_attack_callback)

    if st.session_state["attacks"]:
        st.markdown("---")
        for idx, attack in enumerate(st.session_state["attacks"]):
            cols = st.columns([3, 1, 1, 1, 1])
            cols[0].write(f"**{attack.get('name', '')}** ({attack.get('type', '')})")
            cols[1].write(f"Accuracy: {attack.get('accuracy', '')}")
            cols[2].write(f"Damage: {attack.get('damage', '')} ({attack.get('damage_mode', '')})")
            cols[3].write(f"Affinity: {attack.get('affinity', 'physical')}")
            if cols[4].button("Remove", key=f"remove_attack_{idx}"):
                remove_attack(idx)
            if attack.get("note"):
                st.caption(attack["note"])

with tabs[3]:
    st.header("Skills")
    skills = SPECIES_RULES[st.session_state["species"]]["starting_skills"]
    level_bonus = st.session_state["level"] // 10
    st.write(f"Base skills for {st.session_state['species'].capitalize()}: {skills}")
    st.write(f"Extra skills from level: {level_bonus}")
    st.write(f"Total skill count: {skills + level_bonus}")
    st.markdown("---")

    st.subheader("Spells")
    st.session_state["_new_spell"] = st.text_input("New spell", value=st.session_state["_new_spell"])
    st.button("Add Spell", on_click=_add_spell_callback)
    for idx, spell in enumerate(st.session_state["spells"]):
        cols = st.columns([8, 1])
        cols[0].write(spell)
        if cols[1].button("Remove", key=f"remove_spell_{idx}"):
            st.session_state["spells"].pop(idx)

with tabs[4]:
    st.header("Stats")
    update_adversary_stats()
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
    secondary = st.session_state["secondary_stats"]
    st.metric("Initiative", secondary["initiative"])
    st.metric("Defense", secondary["defense"])
    st.metric("Magic Defense", secondary["magic_defense"])
    st.metric("Max HP", secondary["max_hp"])
    st.metric("Max MP", secondary["max_mp"])
    st.metric("Accuracy Bonus", f"+{secondary['accuracy_bonus']}")
    st.metric("Damage Bonus", f"+{secondary['damage_bonus']}")

st.markdown("---")
left, right = st.columns([1, 2])
with left:
    if st.button("Save Adversary"):
        save_adversary()

    if st.session_state.get("pending_overwrite", False):
        st.warning("An adversary with this name already exists.")
        st.button("Confirm Overwrite", on_click=_confirm_overwrite_callback)
        st.button("Cancel", on_click=_cancel_overwrite_callback)

with right:
    st.subheader("Preview")
    st.json(build_preview())
