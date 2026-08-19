import streamlit as st
from pathlib import Path
from textwrap import dedent

from dialogue.dialogue_manager import DialogueManager
from retrieval.tfidf_retriever import TfidfRetriever
from extraction.answer_extractor import AnswerExtractor
from knowledge.knowledge_base import KnowledgeBase

EXAMPLE_QUESTIONS = (
    ("🎬", "Who directed Inception?"),
    ("🦸", "Who is the lead actor in Interstellar?"),
    ("❤️", "Who played the Joker in The Dark Knight?"),
    ("🚀", "When was Interstellar released?"),
    ("🎞️", "What is The Dark Knight about?"),
    ("🎭", "Who directed The Prestige?"),
)

st.set_page_config(
    page_title="MovieMind",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    f"<style>{Path(__file__).with_name('styles.css').read_text(encoding='utf-8')}</style>",
    unsafe_allow_html=True,
)

@st.cache_resource
def load_system():
    return DialogueManager(
        retriever=TfidfRetriever("data/documents.txt"),
        extractor=AnswerExtractor(),
        knowledge=KnowledgeBase("data/knowledge_base.json"),
    )

def initialize_session():
    if "messages" not in st.session_state:
        st.session_state.messages = []

def render_brand():
    st.markdown(
        dedent(
            """
        <div class="brand">
            <div class="brand-icon">🎬</div>
            <div class="brand-title">Movie<span>Mind</span></div>
            <div class="brand-subtitle">Your movie knowledge assistant</div>
        </div>
        """
        ),
        unsafe_allow_html=True,
    )

def render_hero():
    st.markdown(
        dedent(
            """
        <div class="hero">
            <div class="hero-title">Ask anything about movies</div>
            <div class="hero-text">
                MovieMind retrieves facts from its knowledge base to answer questions
                about directors, cast, release years, plots, and genres.
            </div>
        </div>
        """
        ),
        unsafe_allow_html=True,
    )

def render_examples():
    st.markdown('<div class="section-title">🍿 Try MovieMind</div>', unsafe_allow_html=True)
    st.caption("Select an example or type your own question below.")

    selected_question = None
    columns = st.columns(3)
    for index, (icon, question) in enumerate(EXAMPLE_QUESTIONS):
        with columns[index % 3]:
            if st.button(
                f"{icon} {question}",
                key=f"example_{index}",
                use_container_width=True,
            ):
                selected_question = question
    return selected_question

def render_conversation():
    if st.session_state.messages:
        st.markdown('<div class="section-title">💬 Conversation</div>', unsafe_allow_html=True)
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
                if message.get("details"):
                    with st.expander("🔎 View answer details"):
                        st.json(message["details"])

def process_query(manager, query: str):
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    with st.chat_message("assistant"):
        with st.spinner("Searching knowledge base..."):
            result = manager.answer(query)
            
            details = {
                "intent": result.get("intent", "unknown"),
                "source": result.get("source", "unknown"),
                "confidence": result.get("confidence", 0.0),
            }
            if result.get("passage"):
                details["retrieved_passage"] = result["passage"]

            answer_text = result.get("answer", "I couldn't find an answer to that question.")
            st.markdown(answer_text)
            
            with st.expander("🔎 View answer details"):
                st.json(details)

    st.session_state.messages.append(
        {"role": "assistant", "content": answer_text, "details": details}
    )

def render_footer_controls(manager):
    if st.session_state.messages:
        st.divider()
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🗑️ Clear Conversation", use_container_width=True):
                st.session_state.messages = []
                if hasattr(manager, "reset"):
                    manager.reset()
                st.rerun()

def main():
    manager = load_system()
    initialize_session()

    render_brand()
    render_hero()
    example_question = render_examples()
    render_conversation()

    chat_input = st.chat_input("Ask MovieMind about a movie...")
    query = chat_input or example_question

    if query:
        process_query(manager, query)
        st.rerun()

    render_footer_controls(manager)

if __name__ == "__main__":
    main()