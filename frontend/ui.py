import os
import httpx
import streamlit as st

API_URL = os.getenv("RAG_API_URL", "http://localhost:8000")

st.set_page_config(page_title="Chat with PDF", page_icon="📚")
st.title("Chat with your PDF")

with st.sidebar:
    st.header("Upload")
    uploaded = st.file_uploader("PDF file", type="pdf")
    if uploaded and st.button("Process PDF"):
        with st.spinner("Reading and indexing..."):
            try:
                r = httpx.post(
                    f"{API_URL}/rag/upload_pdf",
                    files={
                        "file": (uploaded.name, uploaded.getvalue(), "application/pdf")},
                    timeout=120,
                )
            except httpx.RequestError as e:
                st.error(f"Could not reach the API: {e}")
            else:
                if r.status_code == 200:
                    result = r.json()
                    st.success(
                        f"Indexed {result['chunks']} chunks from {result['filename']}")
                else:
                    st.error(r.text)

with st.form("ask_form"):
    question = st.text_input("Your question")
    submitted = st.form_submit_button("Ask", type="primary")

if submitted:
    if not question.strip():
        st.warning("Type a question first.")
    else:
        try:
            with st.spinner("Searching..."):
                r = httpx.post(
                    f"{API_URL}/rag/ask", json={"question": question}, timeout=60
                )
                r.raise_for_status()
        except httpx.RequestError as e:
            st.error(f"Could not reach the API: {e}")
        except httpx.HTTPStatusError as e:
            st.error(f"API error: {e.response.text}")
        else:
            data = r.json()
            st.write(data["answer"])
            if data["sources"]:
                with st.expander("Sources"):
                    for s in data["sources"]:
                        st.write(f"- ({s['score']:.2f}) {s['text']}")
