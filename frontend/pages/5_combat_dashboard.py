"""
Combat Dashboard
Allows quick assembly of combatants from saved Adversaries and Characters.
"""
import sys
from pathlib import Path
from typing import List, Dict, Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import streamlit as st
import ast

from backend.database import SessionLocal
from backend.models import Adversary as ORMAdversary, Character as ORMCharacter
from frontend.utils.combat_helpers import normalize_actor_for_combat, compute_character_secondary_stats

st.set_page_config(page_title="Combat Dashboard", page_icon="⚔️", layout="wide")
st.title("⚔️ Combat Dashboard")

# Add near the top with other session state defaults
st.session_state.setdefault("left_width", 0.8)
st.session_state.setdefault("center_width", 2.4)
st.session_state.setdefault("right_width", 0.8)

# Add this before the three-column layout
with st.expander("⚙️ Pane Width Controls"):
    col1, col2, col3 = st.columns(3)
    w1 = col1.slider("Left", min_value=0.5, max_value=2.0, value=st.session_state["left_width"], step=0.1)
    w2 = col2.slider("Center", min_value=1.0, max_value=4.0, value=st.session_state["center_width"], step=0.1)
    w3 = col3.slider("Right", min_value=0.5, max_value=2.0, value=st.session_state["right_width"], step=0.1)
    st.session_state["left_width"] = w1
    st.session_state["center_width"] = w2
    st.session_state["right_width"] = w3

# Then use these values:
left, center, right = st.columns([st.session_state["left_width"], st.session_state["center_width"], st.session_state["right_width"]])

st.markdown(
    """
    <style>
        input[type='text'] {
            text-align: center;
        }
        .stCheckbox div[data-testid='stMarkdownContainer'] {
            display: flex;
            justify-content: center;
            align-items: center;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def die_to_num(die: str) -> int:
    try:
        return int(die[1:])
    except Exception:
        return 6

def load_adversaries() -> List[Dict[str, Any]]:
    db = SessionLocal()
    try:
        rows = db.query(ORMAdversary).all()
        return [r.__dict__ for r in rows]
    finally:
        db.close()


def load_characters() -> List[Dict[str, Any]]:
    db = SessionLocal()
    try:
        rows = db.query(ORMCharacter).all()
        return [r.__dict__ for r in rows]
    finally:
        db.close()


st.session_state.setdefault("combatants", [])
st.session_state.setdefault("combat_active", False)
st.session_state.setdefault("round", 0)
st.session_state.setdefault("selected_combatant", None)
st.session_state.setdefault("condition_popup", None)
st.session_state.setdefault("popup_open", False)


def open_condition_popup(idx: int) -> None:
    st.session_state["condition_popup"] = idx
    st.session_state["popup_open"] = True


def close_condition_popup() -> None:
    st.session_state["condition_popup"] = None
    st.session_state["popup_open"] = False


def select_combatant(idx: int) -> None:
    st.session_state["selected_combatant"] = idx


def safe_rerun() -> None:
    try:
        st.rerun()
        return
    except Exception:
        pass

    try:
        st.experimental_rerun()
        return
    except Exception:
        pass

    st.session_state.setdefault("_rerun_toggle", False)
    st.session_state["_rerun_toggle"] = not st.session_state["_rerun_toggle"]
    try:
        st.stop()
    except Exception:
        pass


def evaluate_math_expression(expr: str, current: int) -> int:
    if expr is None:
        return current
    expr_text = str(expr).strip()
    if not expr_text:
        return current
    try:
        node = ast.parse(expr_text, mode="eval")

        def validate(node):
            if isinstance(node, ast.Expression):
                return validate(node.body)
            if isinstance(node, ast.BinOp):
                return validate(node.left) and validate(node.right) and isinstance(
                    node.op,
                    (
                        ast.Add,
                        ast.Sub,
                        ast.Mult,
                        ast.Div,
                        ast.FloorDiv,
                        ast.Mod,
                        ast.Pow,
                    ),
                )
            if isinstance(node, ast.UnaryOp):
                return isinstance(node.op, (ast.UAdd, ast.USub)) and validate(node.operand)
            if isinstance(node, ast.Constant):
                return isinstance(node.value, (int, float))
            if isinstance(node, ast.Num):
                return True
            return False

        if not validate(node):
            return current

        value = eval(compile(node, "<ast>", "eval"), {"__builtins__": {}}, {})
        if isinstance(value, bool):
            return current
        return int(value)
    except Exception:
        return current


def apply_field_input(field: str, idx: int) -> None:
    expr_key = f"{field}_expr_{idx}"
    expr_value = st.session_state.get(expr_key, "")
    current_value = int(st.session_state["combatants"][idx].get(field, 0) or 0)
    result = evaluate_math_expression(expr_value, current_value)
    st.session_state["combatants"][idx][field] = result
    st.session_state[expr_key] = str(result)


def cleanup_acted_checkboxes() -> None:
    valid_keys = {f"acted_{i}" for i in range(len(st.session_state.get("combatants", [])))}
    for key in list(st.session_state.keys()):
        if key.startswith("acted_") and key not in valid_keys:
            del st.session_state[key]


def check_round_complete(idx: int) -> None:
    if not st.session_state.get("combat_active"):
        return
    total = len(st.session_state.get("combatants", []))
    if total == 0:
        return
    if all(bool(st.session_state.get(f"acted_{i}", False)) for i in range(total)):
        st.session_state["round"] = st.session_state.get("round", 0) + 1
        for i in range(total):
            st.session_state[f"acted_{i}"] = False


def render_table_value(col, value: Any) -> None:
    col.markdown(
        f"<div style='display:flex; justify-content:center; align-items:center; font-family:inherit; font-size:0.95rem; line-height:1.35; white-space:nowrap; height:2.1rem;'>{value}</div>",
        unsafe_allow_html=True,
    )


def affinity_icons(affinities: dict[str, str]) -> tuple[str, str, str, str]:
    emoji_map = {
        "physical": "⚔️",
        "air": "🍃",
        "bolt": "⚡",
        "dark": "🌑",
        "earth": "🌏",
        "fire": "🔥",
        "ice": "❄️",
        "light": "☀️",
        "poison": "☠️",
    }
    vulns = []
    resists = []
    imms = []
    absorbs = []
    for name, value in (affinities or {}).items():
        icon = emoji_map.get(name, "▫️")
        if value == "vulnerability":
            vulns.append(icon)
        elif value == "resistance":
            resists.append(icon)
        elif value == "immunity":
            imms.append(icon)
        elif value == "absorption":
            absorbs.append(icon)
    return " ".join(vulns), " ".join(resists), " ".join(imms), " ".join(absorbs)


def render_resource_bar(label: str, current: int, maximum: int, color_start: str, color_end: str) -> None:
    pct = max(0, min(1.0, current / max(1, maximum)))
    width_pct = int(pct * 100)
    st.markdown(
        f"""<div style='display:flex; align-items:center; gap:8px;'>
            <span style='min-width:3rem; font-weight:600;'>{label}</span>
            <div style='flex:1; background:#e6e6e6; height:18px; border-radius:8px; overflow:hidden;'>
                <div style='width:{width_pct}%; height:100%; background:linear-gradient(90deg,{color_start},{color_end});'></div>
            </div>
            <span style='min-width:5rem; text-align:right;'>{current} / {maximum}</span>
        </div>""",
        unsafe_allow_html=True,
    )


def add_combatant(actor: Dict[str, Any], kind: str):
    # normalize
    actor_norm = normalize_actor_for_combat(actor, kind=kind)
    # handle duplicates for characters
    if kind == "character":
        for c in st.session_state["combatants"]:
            if c.get("kind") == "character" and c.get("name") == actor_norm["name"]:
                st.warning("Character already in combat")
                return
    # number duplicates for adversaries
    if kind == "adversary":
        base = actor_norm["name"]
        count = sum(1 for c in st.session_state["combatants"] if c.get("name", "").startswith(base))
        if count:
            actor_norm["name"] = f"{base} #{count+1}"
            # also rename previous occurrences without number if needed
            # (keep simple: leave existing names as-is)

    # compute initiative if missing
    try:
        # adversary may have initiative in raw stats
        raw = actor
        init = None
        if isinstance(raw, dict):
            stats = raw.get("stats") or {}
            sec = stats.get("secondary") or {}
            init = sec.get("initiative")
        if init is None:
            # compute for characters from attributes
            attrs = actor_norm.get("attributes", {}) or {}
            init = compute_character_secondary_stats(attrs, level=actor_norm.get("level", 5))["initiative"]
        actor_norm["initiative"] = int(init or 0)
    except Exception:
        actor_norm["initiative"] = 0

    st.session_state["combatants"].append(actor_norm)


adversaries = load_adversaries()
characters = load_characters()

left, center, right = st.columns([0.8, 2.4, 0.8])

with left:
    st.subheader("Adversary Almanac")
    search = st.text_input("Search adversaries", key="adv_search")
    filtered = [a for a in adversaries if search.lower() in (a.get("name") or "").lower()]
    for a in filtered:
        level = int((a.get("stats") or {}).get("secondary", {}).get("level", 5) or 5)
        level = max(5, level)
        cols = st.columns([4, 1])
        if cols[0].button(a.get("name"), key=f"add_adv_{a.get('id')}"):
            add_combatant(a, "adversary")
        cols[1].write(f"Lvl {level}")

with center:
    st.subheader("Combatants")
    char_search = st.text_input("Add character (type 3+ chars)", key="char_search")
    if len(char_search) >= 3:
        matches = [c for c in characters if char_search.lower() in (c.get("name") or "").lower()]
        names = [m.get("name") for m in matches]
        if names:
            sel = st.selectbox("Matches", names, key="char_matches")
            if st.button("Add Character"):
                chosen = next((m for m in matches if m.get("name") == sel), None)
                if chosen:
                    add_combatant(chosen, "character")

    st.markdown("---")
    if st.session_state["combat_active"]:
        if st.button("End Combat ❌"):
            st.session_state["combat_active"] = False
            st.session_state["round"] = 0
            st.session_state["turn_index"] = 0
            st.session_state["initiative_order"] = []
    else:
        if st.button("Initiate Combat ⚔️") and st.session_state["combatants"]:
            inits = [(i, c.get("initiative", 0)) for i, c in enumerate(st.session_state["combatants"])]
            inits_sorted = sorted(inits, key=lambda x: (x[1], st.session_state["combatants"][x[0]].get("level", 0)), reverse=True)
            order = [idx for idx, _ in inits_sorted]
            st.session_state["initiative_order"] = order
            st.session_state["combat_active"] = True
            st.session_state["round"] = 1
            st.session_state.setdefault("turn_index", 0)
    st.markdown(f"**Round:** {st.session_state.get('round', 0)}")

    # TODO: row drag-and-drop reorder not implemented yet

    if st.session_state["combatants"]:
        headers = [
            "Acted",
            "Name",
            "Lvl",
            "HP",
            "MP",
            "IP",
            "D",
            "MD",
            "VUL",
            "RES",
            "IMU",
            "ABS",
            "Cond",
        ]
        row_widths = [0.6, 2.5, 1, 1, 1, 1, 0.9, 0.9, 0.9, 0.9, 0.9, 0.9, 0.8]
        header_cols = st.columns(row_widths)
        for col, label in zip(header_cols, headers):
            col.markdown(
                f"<div style='font-weight:600; white-space:nowrap; font-size:0.95rem;'>{label}</div>",
                unsafe_allow_html=True,
            )

        cleanup_acted_checkboxes()
        for idx, c in enumerate(st.session_state["combatants"]):
            st.session_state.setdefault(f"acted_{idx}", False)
            attrs = c.get("attributes", {}) or {}
            current_hp = int(c.get("current_hp", 0) or 0)
            max_hp = int(c.get("max_hp", 1) or 1)
            current_mp = int(c.get("current_mp", 0) or 0)
            max_mp = int(c.get("max_mp", 1) or 1)
            current_ip = int(c.get("current_ip", 0) or 0)
            defense = c.get("defense", 0)
            magic_defense = c.get("magic_defense", 0)
            affs = c.get("affinity", {}) or {}
            vulns, resists, imms, absorbs = affinity_icons(affs)

            row_widths = [0.6, 2.5, 1, 1, 1, 1, 0.9, 0.9, 0.9, 0.9, 0.9, 0.9, 0.8]
            cols = st.columns(row_widths)
            acted_key = f"acted_{idx}"
            with cols[0]:
                st.checkbox("", key=acted_key, value=st.session_state.get(acted_key, False), on_change=check_round_complete, args=(idx,), label_visibility="collapsed")
            if cols[1].button(c.get("name", "Unnamed"), key=f"select_{idx}"):
                select_combatant(idx)
            render_table_value(cols[2], c.get("level", 0))
            hp_key = f"current_hp_expr_{idx}"
            cols[3].text_input("", key=hp_key, value=st.session_state.get(hp_key, str(current_hp)), on_change=apply_field_input, args=("current_hp", idx))
            mp_key = f"current_mp_expr_{idx}"
            cols[4].text_input("", key=mp_key, value=st.session_state.get(mp_key, str(current_mp)), on_change=apply_field_input, args=("current_mp", idx))
            ip_key = f"current_ip_expr_{idx}"
            cols[5].text_input("", key=ip_key, value=st.session_state.get(ip_key, str(current_ip)), on_change=apply_field_input, args=("current_ip", idx))
            render_table_value(cols[6], defense)
            render_table_value(cols[7], magic_defense)
            render_table_value(cols[8], vulns)
            render_table_value(cols[9], resists)
            render_table_value(cols[10], imms)
            render_table_value(cols[11], absorbs)
            if cols[12].button("+", key=f"conditions_{idx}"):
                open_condition_popup(idx)
            if cols[12].button("🗑️", key=f"remove_{idx}_row"):
                st.session_state["combatants"].pop(idx)
                if "initiative_order" in st.session_state:
                    order = st.session_state.get("initiative_order", [])
                    order = [o for o in order if o != idx]
                    order = [o - 1 if o > idx else o for o in order]
                    st.session_state["initiative_order"] = order
                    if "turn_index" in st.session_state and st.session_state["turn_index"] >= len(order):
                        st.session_state["turn_index"] = max(0, len(order) - 1)
                cleanup_acted_checkboxes()
                safe_rerun()

            if st.session_state.get("popup_open") and st.session_state.get("condition_popup") == idx:
                with st.modal("condition_modal", title="Conditions"):
                    st.write("Condition menu stub")
                    if st.button("OK", key=f"conditions_ok_{idx}"):
                        close_condition_popup()

    else:
        st.write("No combatants have been added yet.")

with right:
    sel_index = st.session_state.get("selected_combatant")
    current_actor = None
    if sel_index is not None and 0 <= sel_index < len(st.session_state["combatants"]):
        current_actor = st.session_state["combatants"][sel_index]
    elif st.session_state.get("initiative_order"):
        order = st.session_state.get("initiative_order", [])
        ti = st.session_state.get("turn_index", 0)
        if 0 <= ti < len(order):
            current_actor = st.session_state["combatants"][order[ti]]

    if current_actor is None and st.session_state["combatants"]:
        current_actor = st.session_state["combatants"][0]

    st.subheader("Details")
    if current_actor is None:
        st.write("No combatant selected.")
    else:
        st.write(f"**{current_actor.get('name', 'Unnamed')}**")
        render_resource_bar(
            "HP",
            int(current_actor.get("current_hp", 0) or 0),
            int(current_actor.get("max_hp", 1) or 1),
            "#66cc66",
            "#2e8b57",
        )
        render_resource_bar(
            "MP",
            int(current_actor.get("current_mp", 0) or 0),
            int(current_actor.get("max_mp", 1) or 1),
            "#40e0d0",
            "#20b2aa",
        )
        render_resource_bar(
            "IP",
            int(current_actor.get("current_ip", 0) or 0),
            int(current_actor.get("max_ip", 0) or 0) or 1,
            "#9b59b6",
            "#8e44ad",
        )
        st.markdown("---")
        raw = current_actor.get("raw", {}) or {}
        species = raw.get("species") or (raw.get("traits") or {}).get("species") or "Unknown"
        classes = raw.get("classes") or {}
        spells = raw.get("spells") or {}
        skill_count = (
            (raw.get("stats") or {}).get("secondary", {}).get("skill_count")
            or (raw.get("stats") or {}).get("statistics", {}).get("skill_count")
        )
        skills_list = []
        if isinstance(classes, dict):
            skills_list.extend([f"{name} L{lvl}" for name, lvl in classes.items()])
        if isinstance(spells, dict):
            skills_list.extend(list(spells.keys()))
        elif isinstance(spells, list):
            skills_list.extend([str(spell) for spell in spells])
        skills_label = ", ".join(skills_list) if skills_list else "None"
        if skill_count is not None:
            skills_label = f"{skills_label} (Count: {skill_count})" if skills_label != "None" else f"Count: {skill_count}"

        attributes = current_actor.get("attributes") or raw.get("attributes") or {}
        stat_rows = [
            ("MIG", die_to_num(attributes.get("Might", "d6"))),
            ("DEX", die_to_num(attributes.get("Dexterity", "d6"))),
            ("INS", die_to_num(attributes.get("Insight", "d6"))),
            ("WLP", die_to_num(attributes.get("Willpower", "d6"))),
        ]

        attacks = raw.get("attacks") or []
        if isinstance(attacks, dict):
            attacks_list = [f"{name}: {value}" for name, value in attacks.items()]
        elif isinstance(attacks, list):
            attacks_list = [str(item) for item in attacks]
        else:
            attacks_list = [str(attacks)]

        abilities = raw.get("abilities") or []
        if isinstance(abilities, dict):
            abilities_list = [f"{name}: {value}" for name, value in abilities.items()]
        elif isinstance(abilities, list):
            abilities_list = [str(item) for item in abilities]
        else:
            abilities_list = [str(abilities)]

        st.write(f"**Species:** {species}")
        st.write(f"**Skills:** {skills_label}")
        st.write("**Attributes:**")
        attr_cols = st.columns(2)
        for i, (label, stat_value) in enumerate(stat_rows):
            with attr_cols[i % 2]:
                st.markdown(f"**{label}**")
                st.write(stat_value)

        st.write("**Attacks:**")
        attack_rows = []
        if isinstance(attacks, dict):
            for name, attack in attacks.items():
                if isinstance(attack, dict):
                    attack_rows.append({
                        "Name": attack.get("name", name),
                        "Type": attack.get("type", ""),
                        "Accuracy": attack.get("accuracy", ""),
                        "Damage Mode": attack.get("damage_mode", ""),
                        "Affinity": attack.get("affinity", "physical"),
                    })
                else:
                    attack_rows.append({"Name": str(name), "Type": "", "Accuracy": str(attack), "Damage Mode": "", "Affinity": "physical"})
        elif isinstance(attacks, list):
            for attack in attacks:
                if isinstance(attack, dict):
                    attack_rows.append({
                        "Name": attack.get("name", ""),
                        "Type": attack.get("type", ""),
                        "Accuracy": attack.get("accuracy", ""),
                        "Damage Mode": attack.get("damage_mode", ""),
                        "Affinity": attack.get("affinity", "physical"),
                    })
                else:
                    attack_rows.append({"Name": str(attack), "Type": "", "Accuracy": "", "Damage Mode": "", "Affinity": "physical"})
        if attack_rows:
            st.table(attack_rows)
        else:
            st.write("None")

        st.write("**Abilities:**")
        if abilities_list:
            for ability in abilities_list:
                st.write(f"- {ability}")
        else:
            st.write("None")


def die_to_num(die: str) -> int:
    try:
        return int(die[1:])
    except Exception:
        return 6

