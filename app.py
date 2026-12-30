"""Chat interface:  streamlit run app.py"""
import streamlit as st

import config
import ingest
import pdf_export
import rag

EXAMPLES = {
    ":material/bolt: Amdahl's law": "What does Amdahl's law state?",
    ":material/sort: Parallel merge sort": "How does parallel merge sort work?",
    ":material/sync: Synchronization": "What is synchronization?",
    ":material/memory: Thread basics": "What is a thread?",
    ":material/search: Parallel search": "How does parallel linear search work?",
    ":material/speed: Speedup and efficiency": "How do you calculate speedup and efficiency?",
}
AVATARS = {"user": ":material/person:", "assistant": ":material/smart_toy:"}

st.set_page_config(page_title="PDC Study Assistant", page_icon=":material/hub:")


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


def clear_chat():
    st.session_state.messages = []


def show(message):
    with st.chat_message(message["role"], avatar=AVATARS[message["role"]]):
        st.markdown(message["content"])
        passages = message.get("passages")
        if passages:
            with st.expander(f"Sources ({len(passages)})", icon=":material/menu_book:"):
                for i, p in enumerate(passages, 1):
                    with st.container(border=True):
                        st.markdown(f"**[{i}] {p['source']}**")
                        st.caption(p["location"])
                        st.text(p["text"])


with st.sidebar:
    st.header("PDC Assistant")
    st.write(f"A study assistant for {config.TOPIC}, built with Retrieval-Augmented Generation.")

    st.subheader("How it works")
    st.markdown(
        "1. Searches the course material\n"
        "2. Picks the most relevant passages\n"
        "3. Writes an answer with citations"
    )

    st.subheader("Course files")
    files = sorted(p.name for p in config.DATA_DIR.iterdir() if p.is_file())
    with st.expander(f"{len(files)} files"):
        for name in files:
            st.caption(name)

    st.divider()
    empty = not st.session_state.messages
    st.button("New chat", icon=":material/add:", on_click=clear_chat,
              width="stretch", disabled=empty)
    st.download_button(
        "Download PDF", b"" if empty else pdf_export.chat_to_pdf(st.session_state.messages),
        "pdc_chat.pdf", "application/pdf", icon=":material/download:",
        width="stretch", disabled=empty)

st.title(":violet[PDC] Study Assistant")
st.caption("Answers come from your course material, with the source for each one.")

typed = st.chat_input("Ask about parallel and distributed computing...")
clicked = None

if not st.session_state.messages and not typed:
    welcome = st.empty()
    with welcome.container():
        st.subheader("What would you like to revise?")
        columns = st.columns(2)
        for i, (label, prompt) in enumerate(EXAMPLES.items()):
            if columns[i % 2].button(label, width="stretch"):
                clicked = prompt
    if clicked:
        welcome.empty()

for message in st.session_state.messages:
    show(message)

question = typed or clicked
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
        # Rerun so the sidebar buttons reflect the new conversation.
        st.rerun()
