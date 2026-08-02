"""
Emarillion - Everspanning Lobby
Browse saved characters from the local database.
"""

import sys
from pathlib import Path
from typing import Any

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from backend.database import SessionLocal, engine, Base
from backend.models import Character as ORMCharacter

Base.metadata.create_all(bind=engine)

st.set_page_config(page_title="Everspanning Lobby", page_icon="🏛️", layout="wide")
st.title("🏛️ Everspanning Lobby")
st.markdown("This is where saved characters can be reviewed, edited, or removed from the database.")


def safe_rerun() -> None:
    try:
        st.experimental_rerun()
    except Exception:
        # Fallback for Streamlit builds without experimental rerun
        st.session_state.setdefault("_rerun_toggle", False)
        st.session_state["_rerun_toggle"] = not st.session_state["_rerun_toggle"]
        try:
            st.stop()
        except Exception:
            pass


def load_characters() -> list[dict[str, Any]]:
    db = SessionLocal()
    try:
        rows = db.query(ORMCharacter).order_by(ORMCharacter.id.desc()).all()
        results: list[dict[str, Any]] = []
        for row in rows:
            stats = row.stats or {}
            classes = row.classes or {}
            results.append(
                {
                    "id": row.id,
                    "uid": getattr(row, "uid", None),
                    "name": row.name,
                    "level": int(row.level or 0),
                    "description": (row.traits or {}).get("description", ""),
                    "classes": classes,
                    "stats": stats,
                }
            )
        return results
    finally:
        db.close()


def delete_character(character_id: int) -> None:
    db = SessionLocal()
    try:
        char = db.get(ORMCharacter, character_id)
        if char:
            db.delete(char)
            db.commit()
            st.success(f"Deleted character '{char.name}'")
    except Exception as exc:
        st.error(f"Could not delete character: {exc}")
    finally:
        db.close()


characters = load_characters()
if not characters:
    st.info("No saved characters found yet. Use Otherwordly Crossroads to create one.")
    st.stop()

for character in characters:
    cols = st.columns([5, 2, 1])
    with cols[0]:
        st.markdown(f"### {character['name']}")
        st.write(f"**Level:** {character['level']}")
        st.write(f"**Classes:** {', '.join([f'{c} ({lvl})' for c, lvl in character['classes'].items()]) or 'None'}")
        st.write(f"**Description:** {character['description']}")
    with cols[1]:
        if st.button("✏️ Edit", key=f"edit_char_{character['id']}"):
            st.session_state["edit_character_id"] = character["id"]
            st.session_state["edit_character_loaded"] = False
            st.switch_page("pages/1_otherwordly_crossroads.py")
    with cols[2]:
        if st.button("🗑️ Delete", key=f"delete_char_{character['id']}"):
            delete_character(character["id"])
            safe_rerun()
    st.markdown("---")
