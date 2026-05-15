import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from _loader import load_util

db        = load_util("database",  "database.py")
ai_engine = load_util("ai_engine", "ai_engine.py")

get_recent_logs   = db.get_recent_logs
init_db           = db.init_db
generate_insights = ai_engine.generate_insights


def render():
    init_db()

    st.markdown("""
    <div class="page-header">
        <h1>🤖 AI Insights</h1>
        <p>Let the AI identify patterns in your symptom data and prepare questions for your doctor.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="card-title">🔑 Groq API Key</div>', unsafe_allow_html=True)
    if "groq_api_key" not in st.session_state:
        st.session_state.groq_api_key = ""

    api_key = st.text_input("Enter your Groq API key", value=st.session_state.groq_api_key,
                            type="password", placeholder="gsk_…",
                            help="Get a free key at console.groq.com")
    st.session_state.groq_api_key = api_key

    if not api_key:
        st.markdown("""
        <div class="warning-box">
            🔑 Enter your <a href="https://console.groq.com" target="_blank">Groq API key</a> above to enable AI analysis.
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    days_window = st.slider("Analyze the past N days", min_value=7, max_value=30, value=14, step=1)
    df = get_recent_logs(days=days_window)

    if df.empty:
        st.markdown("""
        <div class="info-box">
            📭 No symptom data found. Please log some symptoms or load demo data from the Dashboard.
        </div>
        """, unsafe_allow_html=True)
        return

    col1, col2, col3 = st.columns(3)
    col1.metric("Entries to Analyze", len(df))
    col2.metric("Symptoms", df["symptom"].nunique())
    col3.metric("Avg Severity", f"{df['severity'].mean():.1f}/10")

    st.markdown("---")

    if st.button("🔍 Generate AI Insights", use_container_width=True, disabled=not bool(api_key)):
        with st.spinner("Analyzing your symptom patterns…"):
            result = generate_insights(df, api_key)
        if result["success"]:
            st.session_state["last_insights"] = result["text"]
            st.success("✅ Analysis complete!")
        else:
            st.error(f"❌ AI Error: {result['error']}")

    if st.session_state.get("last_insights"):
        st.markdown("---")
        st.markdown('<div class="card-title">📋 AI Analysis Report</div>', unsafe_allow_html=True)
        st.markdown(st.session_state["last_insights"])
        st.download_button("⬇️ Download Report", st.session_state["last_insights"],
                           file_name="symptom_insights.txt", mime="text/plain")
        st.markdown("""
        <div class="disclaimer-footer">
            🩺 <strong>This summary is for informational purposes only.</strong><br>
            Please share these observations with your oncology nurse or doctor.
        </div>
        """, unsafe_allow_html=True)