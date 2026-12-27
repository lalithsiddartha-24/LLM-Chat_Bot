import os

import streamlit as st
from rag_pipeline import generate_response

st.set_page_config(page_title="RAG-Assistant")
st.title("RAG-Assistant")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# rag_pipeline imports llm, which loads .env before this check.
has_groq_api_key = bool(os.environ.get("GROQ_API_KEY"))
if not has_groq_api_key:
    st.warning(
        "GROQ_API_KEY is not set. Add it to .env or the environment, then restart the app."
    )

query = st.chat_input("Ask your document", disabled=not has_groq_api_key)
if query:
    st.session_state.messages.append({
        "role": "user",
        "content": query,
    })

    with st.chat_message("user"):
        st.markdown(query)

    with st.chat_message("assistant"):
        with st.spinner("Searching documents"):
            response = generate_response(query)
        st.markdown(response)

    st.session_state.messages.append({
        "role": "assistant",
        "content": response,
    })
