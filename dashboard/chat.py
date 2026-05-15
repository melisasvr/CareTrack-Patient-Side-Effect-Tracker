import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from _loader import load_util

db        = load_util("database",  "database.py")
ai_engine = load_util("ai_engine", "ai_engine.py")

get_recent_logs  = db.get_recent_logs
init_db          = db.init_db
chat_with_data   = ai_engine.chat_with_data

SUGGESTED_QUESTIONS = [
    "Which day was my nausea the worst?",
    "How has my fatigue changed since treatment?",
    "What's the overall pattern in my symptoms?",
    "Which symptom improved the most?",
    "When did my symptoms start getting better?",
    "What should I tell my doctor at my next visit?",
]


def render():
    init_db()

    st.markdown("""
    <div class="page-header">
        <h1>💬 Chat with My Data</h1>
        <p>Ask questions about your symptom history in plain language.</p>
    </div>
    """, unsafe_allow_html=True)

    if "groq_api_key" not in st.session_state:
        st.session_state.groq_api_key = ""

    api_key = st.text_input("Groq API Key", value=st.session_state.groq_api_key,
                            type="password", placeholder="gsk_…")
    st.session_state.groq_api_key = api_key

    if not api_key:
        st.markdown("""
        <div class="warning-box">🔑 Enter your Groq API key to start chatting.</div>
        """, unsafe_allow_html=True)
        return

    df = get_recent_logs(days=14)
    if df.empty:
        st.markdown("""
        <div class="info-box">📭 No data yet. Load demo data from the Dashboard first.</div>
        """, unsafe_allow_html=True)
        return

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = [{
            "role": "assistant",
            "content": (
                f"I'm looking at your symptom logs from the last 14 days — "
                f"**{len(df)} entries** covering **{df['symptom'].nunique()} symptoms**. "
                f"What would you like to explore?"
            ),
        }]

    st.markdown("**💡 Suggested questions:**")
    cols = st.columns(3)
    for i, q in enumerate(SUGGESTED_QUESTIONS):
        with cols[i % 3]:
            if st.button(q, key=f"sq_{i}", use_container_width=True):
                st.session_state["pending_question"] = q

    st.markdown("---")

    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    for msg in st.session_state.chat_messages:
        css_class = "chat-bubble-user" if msg["role"] == "user" else "chat-bubble-ai"
        prefix = "" if msg["role"] == "user" else "🤖 "
        st.markdown(f'<div class="{css_class}">{prefix}{msg["content"]}</div>',
                    unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    user_input = st.chat_input("Ask about your symptom data…")
    question = st.session_state.pop("pending_question", None) or user_input

    if question:
        st.session_state.chat_messages.append({"role": "user", "content": question})
        with st.spinner("Thinking…"):
            result = chat_with_data(
                messages_history=st.session_state.chat_messages[:-1],
                user_message=question, df=df, api_key=api_key,
            )
        reply = result["text"] if result["success"] else f"⚠️ Error: {result['error']}"
        st.session_state.chat_messages.append({"role": "assistant", "content": reply})
        st.rerun()

    if len(st.session_state.chat_messages) > 1:
        if st.button("🗑️ Clear conversation"):
            st.session_state.chat_messages = []
            st.rerun()

    st.markdown("""
    <div class="disclaimer-footer">
        🩺 This AI assistant only helps you understand your own logged data.
        Always consult your oncology team.
    </div>
    """, unsafe_allow_html=True)