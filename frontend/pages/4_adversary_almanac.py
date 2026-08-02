"""
Emarillion - Adversary Almanac
Browse saved adversaries from the local database.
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

st.set_page_config(page_title="Adversary Almanac", page_icon="📖", layout="wide")
st.title("📖 Adversary Almanac")
st.markdown("This is where saved adversaries can be reviewed, edited, or removed from the database.")


def safe_rerun() -> None:
    try:
        st.experimental_rerun()
    except Exception:
        st.session_state.setdefault("_rerun_toggle", False)
        st.session_state["_rerun_toggle"] = not st.session_state["_rerun_toggle"]
        try:
            st.stop()
        except Exception:
            pass


def load_adversaries() -> list[dict[str, Any]]:
    db = SessionLocal()
    try:
        rows = db.query(ORMAdversary).order_by(ORMAdversary.id.desc()).all()
        results: list[dict[str, Any]] = []
        for row in rows:
            adv_stats = row.stats or {}
            secondary = adv_stats.get("secondary", {})
            results.append(
                {
                    "id": row.id,
                    "name": row.name,
                    "level": int(secondary.get("level", 0)),
                    "species": row.species,
                    "description": (row.traits or {}).get("description", ""),
                    "abilities": row.abilities or [],
                    "attributes": adv_stats.get("attributes", {}),
                    "skill_count": adv_stats.get("skill_count", 0),
                }
            )
        return results
    finally:
        db.close()


def delete_adversary(adversary_id: int) -> None:
    db = SessionLocal()
    try:
        adv = db.get(ORMAdversary, adversary_id)
        if adv:
            db.delete(adv)
            db.commit()
            st.success(f"Deleted adversary '{adv.name}'")
    except Exception as exc:
        st.error(f"Could not delete adversary: {exc}")
    finally:
        db.close()


adversaries = load_adversaries()
if not adversaries:
    st.info("No saved adversaries found yet. Use Transdimensional Actualizer to create one.")
    st.stop()

for adversary in adversaries:
    cols = st.columns([5, 2, 1])
    with cols[0]:
        st.markdown(f"### {adversary['name']}")
        st.write(f"**Level:** {adversary['level']}")
        st.write(f"**Species:** {adversary['species']}")
        st.write(f"**Description:** {adversary['description']}")
    with cols[1]:
        if st.button("✏️ Edit", key=f"edit_adv_{adversary['id']}"):
            st.session_state["edit_adversary_id"] = adversary["id"]
            st.session_state["edit_adversary_loaded"] = False
            st.switch_page("pages/3_transdimensional_actualizer.py")
    with cols[2]:
        if st.button("🗑️ Delete", key=f"delete_adv_{adversary['id']}"):
            delete_adversary(adversary["id"])
            safe_rerun()
    st.markdown("---")
