"""
Emarillion - Skills Catalogue (stub)
Page stub for building and listing skills for use by characters and adversaries.
"""

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

st.set_page_config(page_title="Skills Catalogue", page_icon="📚", layout="wide")
st.title("📚 Skills Catalogue")
st.markdown("This page is a placeholder for creating and managing skill definitions used by characters and adversaries.")

st.subheader("Planned features")
st.write("- Create skill entries (name, description, rank requirements)")
st.write("- Tag skills for classes/species")
st.write("- Export/import skill lists")

st.info("Skills catalogue is a stub. Implement skill CRUD and references in the Transdimensional Actualizer later.")
