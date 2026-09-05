import os

import httpx
import streamlit as st

API = os.environ.get("DOCMIND_API", "http://localhost:8100")

st.set_page_config(page_title="DocMind", layout="wide")
st.title("DocMind")
st.caption("Cited answers from your PDFs. If it is not in the documents, the app says so.")

if "history" not in st.session_state:
    st.session_state.history = []

uploaded = st.file_uploader("Upload a PDF", type=["pdf"])
if uploaded and st.button("Ingest"):
    files = {"file": (uploaded.name, uploaded.getvalue(), "application/pdf")}
    try:
        res = httpx.post(f"{API}/ingest", files=files, timeout=60)
        st.write(res.json())
    except httpx.HTTPError as exc:
        st.error(str(exc))

q = st.text_input("Question")
if st.button("Ask") and q:
    try:
        res = httpx.post(f"{API}/ask", json={"question": q}, timeout=60)
        data = res.json()
        st.session_state.history.append((q, data))
    except httpx.HTTPError as exc:
        st.error(str(exc))

for question, data in reversed(st.session_state.history):
    st.markdown(f"**You:** {question}")
    st.text(data.get("answer", ""))
    for src in data.get("sources", []):
        st.text(f"Source: {src['filename']}, page {src['page']}")
    st.divider()
