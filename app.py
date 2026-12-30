"""Chat interface:  streamlit run app.py"""
import streamlit as st

import config
import ingest
import rag

st.set_page_config(page_title="PDC Study Assistant")
st.title("PDC Study Assistant")
st.caption(f"Ask about {config.TOPIC}. Answers come from the course material.")


@st.cache_resource(show_spinner="Indexing the course material (first run only)...")
def build_index():
    """A fresh deployment has no index yet, so build it from data/."""
    if not config.DB_DIR.exists():
        if not any(p.is_file() for p in config.DATA_DIR.rglob("*")):
            raise RuntimeError("No course material found in data/.")
        ingest.main()


try:
    build_index()
except Exception as error:
    st.error(f"Setup failed: {error}")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []


def show(message):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("passages"):
            with st.expander("Sources"):
                for i, p in enumerate(message["passages"], 1):
                    st.markdown(f"**[{i}] {p['source']}, {p['location']}**")
                    st.text(p["text"])


for message in st.session_state.messages:
    show(message)

question = st.chat_input("Your question")
if question:
    history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages]
    show({"role": "user", "content": question})
    try:
        with st.spinner("Searching the material..."):
            reply, passages = rag.answer(question, history)
    except Exception as error:
        st.error(f"Could not answer: {error}")
    else:
        message = {"role": "assistant", "content": reply, "passages": passages}
        st.session_state.messages += [{"role": "user", "content": question}, message]
        show(message)
