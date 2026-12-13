"""Streamlit interface for the hint-first programming tutor."""

from __future__ import annotations

import os

import requests
import streamlit as st

API_URL = os.getenv("TUTOR_API_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(page_title="Code Coach", page_icon="🧑‍💻", layout="wide")
st.title("🧑‍💻 Code Coach")
st.caption(
    "Un tutor de programación que te ayuda a encontrar el error con pistas, "
    "no haciendo el ejercicio por ti."
)

try:
    health = requests.get(f"{API_URL}/health", timeout=3).json()
    if health.get("backend") == "offline-demo":
        st.info(
            "Modo demostración local: configura un proveedor compatible para "
            "obtener respuestas generativas."
        )
except requests.RequestException:
    st.error("No encuentro la API. Arráncala primero con `uvicorn code_tutor.api:app --reload`.")

with st.sidebar:
    st.header("Cómo practicar")
    st.markdown(
        "1. Pega el fragmento que falla.\n"
        "2. Añade el error o explica qué esperabas.\n"
        "3. Prueba la pista y vuelve con el resultado."
    )
    st.markdown("**Ejemplos**")
    if st.button("¿Por qué sale IndexError?", use_container_width=True):
        st.session_state["question"] = "¿Por qué aparece IndexError al recorrer esta lista?"
        st.session_state["error"] = "IndexError: list index out of range"
    if st.button("No entiendo este bucle", use_container_width=True):
        st.session_state["question"] = "Ayúdame a entender por qué este bucle no termina."
    if st.button("Revisar mi función", use_container_width=True):
        st.session_state["question"] = "Mi función devuelve un resultado distinto del esperado."

left, right = st.columns([1, 1])
with left:
    language = st.selectbox("Lenguaje", ["Python", "JavaScript", "Java", "C++", "Otro"])
    level = st.select_slider("Nivel", options=["Empezando", "Intermedio", "Avanzado"])
    code = st.text_area(
        "Tu código", height=260, placeholder="Pega aquí solo el fragmento relevante…"
    )
with right:
    question = st.text_area(
        "¿Qué intentas hacer?",
        height=120,
        key="question",
        placeholder="Explica qué esperabas y qué ocurre…",
    )
    error = st.text_area(
        "Mensaje de error (opcional)",
        height=90,
        key="error",
        placeholder="Copia el traceback relevante…",
    )
    stage = st.radio(
        "Cuánta ayuda quieres",
        [1, 2, 3],
        horizontal=True,
        format_func=lambda n: {1: "Pista", 2: "Más guía", 3: "Un poco más"}[n],
    )

if st.button("💡 Dame una pista", type="primary", use_container_width=True):
    if not question.strip():
        st.warning("Cuéntame qué intentas hacer para poder darte una pista útil.")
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
            st.error(f"No se pudo obtener una pista: {exc}")

answer = st.session_state.get("last_answer")
if answer:
    st.divider()
    st.subheader("Pista para avanzar")
    st.write(answer["hint"])
    st.markdown(f"**Piensa en esto:** {answer['question']}")
    st.markdown(f"**Siguiente paso:** {answer['next_step']}")
    st.caption(f"Backend: {answer['backend']} · ID: {answer['request_id'][:8]}")
    col_good, col_bad, _ = st.columns([1, 1, 5])
    for col, label, rating in [
        (col_good, "👍 Me ayudó", "helpful"),
        (col_bad, "👎 No me ayudó", "not_helpful"),
    ]:
        if col.button(label, key=f"{rating}_{answer['request_id']}"):
            try:
                requests.post(
                    f"{API_URL}/feedback",
                    json={"request_id": answer["request_id"], "rating": rating},
                    timeout=5,
                ).raise_for_status()
                st.toast("Gracias; guardé tu valoración.")
            except requests.RequestException:
                st.warning("No se pudo guardar la valoración.")
