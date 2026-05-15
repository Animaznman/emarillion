"""
Emarillion - Home Page
Main landing page with navigation to all 5 toolkit sections.
"""

import streamlit as st

st.set_page_config(
    page_title="Emarillion",
    page_icon="⚔️",
    layout="centered",
)

st.title("⚔️ Emarillion")
st.markdown("### A Fabula Ultima GM Toolkit")
st.markdown("")
st.markdown(
    "Welcome, Game Master. Choose a tool below to begin:"
)

st.markdown("")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button(
        "🧙 Character Builder",
        use_container_width=True,
        type="primary",
        key="nav_char",
    ):
        st.switch_page("pages/1_character_builder.py")

with col2:
    if st.button(
        "👹 Adversary Builder",
        use_container_width=True,
        key="nav_adversary",
    ):
        st.switch_page("pages/2_adversary_builder.py")

with col3:
    if st.button(
        "📖 Adversary Reference",
        use_container_width=True,
        key="nav_reference",
    ):
        st.switch_page("pages/3_adversary_reference.py")

st.markdown("")

col4, col5, col6 = st.columns(3)

with col4:
    if st.button(
        "⚔️ Combat Dashboard",
        use_container_width=True,
        key="nav_combat",
    ):
        st.switch_page("pages/4_combat_dashboard.py")

with col5:
    if st.button(
        "🤖 Ema (AI Agent)",
        use_container_width=True,
        key="nav_ema",
    ):
        st.switch_page("pages/5_ema.py")

with col6:
    st.empty()

st.markdown("---")
st.caption(
    "Phase 1 — Web application scaffolding. "
    "Backend API at `http://localhost:8000`."
)
