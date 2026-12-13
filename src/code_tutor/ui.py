"""Streamlit interface for the hint-first programming tutor."""

from __future__ import annotations

import os

import requests
import streamlit as st

API_URL = os.getenv("TUTOR_API_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(page_title="Code Coach", page_icon="🧑‍💻", layout="wide")
st.title("🧑‍💻 Code Coach")
st.caption(
    "A programming tutor that helps you find the bug with hints "
    "instead of doing the exercise for you."
)

try:
    health = requests.get(f"{API_URL}/health", timeout=3).json()
    if health.get("backend") == "offline-demo":
        st.info("Local demo mode: configure a compatible provider to get generative responses.")
except requests.RequestException:
    st.error("The API is unavailable. Start it first with `uvicorn code_tutor.api:app --reload`.")

with st.sidebar:
    st.header("How to practice")
    st.markdown(
        "1. Paste the code that fails.\n"
        "2. Add the error or explain what you expected.\n"
        "3. Try the hint and come back with the result."
    )
    st.markdown("**Examples**")
    if st.button("Why am I getting IndexError?", use_container_width=True):
        st.session_state["question"] = "Why do I get IndexError when iterating over this list?"
        st.session_state["error"] = "IndexError: list index out of range"
    if st.button("I don't understand this loop", use_container_width=True):
        st.session_state["question"] = "Help me understand why this loop does not terminate."
    if st.button("Review my function", use_container_width=True):
        st.session_state["question"] = "My function returns a different result than I expected."

left, right = st.columns([1, 1])
with left:
    language = st.selectbox("Language", ["Python", "JavaScript", "Java", "C++", "Other"])
    level = st.select_slider("Skill level", options=["Beginner", "Intermediate", "Advanced"])
    code = st.text_area(
        "Your code", height=260, placeholder="Paste only the relevant snippet here…"
    )
with right:
    question = st.text_area(
        "What are you trying to do?",
        height=120,
        key="question",
        placeholder="Explain what you expected and what happened…",
    )
    error = st.text_area(
        "Error message (optional)",
        height=90,
        key="error",
        placeholder="Paste the relevant traceback…",
    )
    stage = st.radio(
        "How much help do you want?",
        [1, 2, 3],
        horizontal=True,
        format_func=lambda n: {1: "Hint", 2: "More guidance", 3: "A little more"}[n],
    )

if st.button("💡 Give me a hint", type="primary", use_container_width=True):
    if not question.strip():
        st.warning("Tell me what you are trying to do so I can give you a useful hint.")
    else:
        try:
            response = requests.post(
                f"{API_URL}/coach",
                json={
                    "language": language,
                    "level": level,
                    "question": question,
                    "code": code,
                    "error": error,
                    "stage": stage,
                },
                timeout=50,
            )
            response.raise_for_status()
            st.session_state["last_answer"] = response.json()
        except requests.RequestException as exc:
            st.error(f"Could not get a hint: {exc}")

answer = st.session_state.get("last_answer")
if answer:
    st.divider()
    st.subheader("A hint to move forward")
    st.write(answer["hint"])
    st.markdown(f"**Think about this:** {answer['question']}")
    st.markdown(f"**Next step:** {answer['next_step']}")
    st.caption(f"Backend: {answer['backend']} · ID: {answer['request_id'][:8]}")
    col_good, col_bad, _ = st.columns([1, 1, 5])
    for col, label, rating in [
        (col_good, "👍 Helpful", "helpful"),
        (col_bad, "👎 Not helpful", "not_helpful"),
    ]:
        if col.button(label, key=f"{rating}_{answer['request_id']}"):
            try:
                requests.post(
                    f"{API_URL}/feedback",
                    json={"request_id": answer["request_id"], "rating": rating},
                    timeout=5,
                ).raise_for_status()
                st.toast("Thanks; your feedback was saved.")
            except requests.RequestException:
                st.warning("Could not save your feedback.")
