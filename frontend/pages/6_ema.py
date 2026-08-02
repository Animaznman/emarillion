"""
Emarillion — Ema (AI Agent) page
Live transcript and encounter generation (Phase 1 stub).
"""

import streamlit as st
import requests

st.set_page_config(page_title="Ema (AI Agent)", page_icon="🤖", layout="wide")
st.title("🤖 Ema — AI Agent")
st.markdown("Live transcript and encounter generation (Phase 1 stub).")

if "recording" not in st.session_state:
    st.session_state.recording = False
if "transcript" not in st.session_state:
    st.session_state.transcript = ""

col1, col2 = st.columns([1, 3])
with col1:
    if st.session_state.recording:
        if st.button("Stop Listening"):
            st.session_state.recording = False
            st.success("Stopped listening (stub).")
    else:
        if st.button("Start Listening"):
            st.session_state.recording = True
            st.info("Started listening (audio not implemented — use 'Simulate').")

    if st.button("Simulate Transcript Line"):
        line = "The party approaches a ruined chapel and notices strange sigils."
        st.session_state.transcript = (st.session_state.transcript + "\n" + line).strip()

with col2:
    st.text_area("Live Transcript", value=st.session_state.transcript, height=260, key="transcript_area")

st.markdown("")
if st.button("Generate Combat from Transcript"):
    transcript = st.session_state.transcript.strip()
    if not transcript:
        st.warning("Transcript is empty; simulate or paste some text.")
    else:
        try:
            resp = requests.post("http://localhost:8000/adversary", json={"transcript": transcript}, timeout=10)
            if resp.status_code == 200:
                st.success("Adversary generated (mock).")
                try:
                    st.json(resp.json())
                except Exception:
                    st.write(resp.text)
            else:
                st.error(f"Backend error {resp.status_code}: {resp.text}")
        except Exception as e:
            st.error(f"Request failed: {e}")

st.markdown("---")
st.caption("Phase 1 — Transcript capture stub. Audio capture and LLM integration come in Phase 2/3.")
