"""
Emarillion - Home Page
Main landing page with navigation to all 5 toolkit sections.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.database import Base, engine
from backend.models import Character, Adversary, Combat

Base.metadata.create_all(bind=engine)


import streamlit as st

st.set_page_config(
    page_title="Root",
    page_icon="⚔️",
    layout="centered",
)

# Use st.html() for pure CSS (preferred over st.markdown with unsafe_allow_html)
st.html("""
<style>
    .st-key-nav_char button       { background-color: #009999 !important; border-color: #009999 !important; }
    .st-key-nav_lobby button      { background-color: #666699 !important; border-color: #666699 !important; }
    .st-key-nav_adversary button  { background-color: #990033 !important; border-color: #990033 !important; }
    .st-key-nav_Almanac button { background-color: #229911 !important; border-color: #229911 !important; }
    .st-key-nav_combat button     { background-color: #116666 !important; border-color: #116666 !important; }
    .st-key-nav_ema button        { background-color: #FF9999 !important; border-color: #FF9999 !important; }
</style>
""")

st.title("Root")
st.markdown("### ⚔️ Emarillion GM Toolkit")
st.markdown("")
st.markdown(
    "Welcome, Game Master. Choose a tool below to begin:"
)

st.markdown("")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button(
        "🧙 Otherwordly Crossroads",
        use_container_width=True,
        key="nav_char",
    ):
        st.switch_page("pages/1_otherwordly_crossroads.py")

with col2:
    if st.button(
        "🏛️ Everspanning Lobby",
        use_container_width=True,
        key="nav_lobby",
    ):
        st.switch_page("pages/2_everspanning_lobby.py")

with col3:
    if st.button(
        "👹 Transdimensional Actualizer",
        use_container_width=True,
        key="nav_adversary",
    ):
        st.switch_page("pages/3_transdimensional_actualizer.py")

st.markdown("")

col4, col5, col6 = st.columns(3)

with col4:
    if st.button(
        "📖 Adversary Almanac",
        use_container_width=True,
        key="nav_almanac",
    ):
        st.switch_page("pages/4_adversary_almanac.py")

with col5:
    if st.button(
        "⚔️ Combat Dashboard",
        use_container_width=True,
        key="nav_combat",
    ):
        st.switch_page("pages/5_combat_dashboard.py")

with col6:
    if st.button(
        "🤖 Ema (AI Agent)",
        use_container_width=True,
        key="nav_ema",
    ):
        st.switch_page("pages/6_ema.py")

st.markdown("---")
st.caption(
    "Phase 1 — Web application scaffolding. "
    "Backend API at `http://localhost:8000`."
)

