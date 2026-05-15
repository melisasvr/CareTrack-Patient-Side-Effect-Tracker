import streamlit as st
import importlib.util
import sys
from pathlib import Path

st.set_page_config(
    page_title="CareTrack — Symptom Tracker",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Inject global CSS (absolute path so it works from any working directory) ──
ROOT = Path(__file__).parent
css_path = ROOT / "components" / "styles.css"
if css_path.exists():
    with open(css_path, encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
else:
    st.warning(f"⚠️ styles.css not found at: {css_path}")

# ── Also force light theme via inline CSS fallback ────────────────────────────
st.markdown("""
<style>
/* Force light backgrounds on all inputs regardless of Streamlit theme */
.stApp { background: #f8fafc !important; color: #1e293b !important; }
.stTextInput input, .stTextArea textarea, .stNumberInput input,
.stSelectbox > div > div { 
    background: #ffffff !important; 
    color: #1e293b !important; 
    border: 1.5px solid #e2e8f0 !important;
}
.stSlider .stMarkdown { color: #1e293b !important; }
label, .stRadio label, .stSelectbox label, 
.stTextInput label, .stSlider label { color: #1e293b !important; }
.stButton > button { 
    background: #0f6b63 !important; 
    color: white !important; 
}
</style>
""", unsafe_allow_html=True)


def load_page(module_name: str, file_path: Path):
    if module_name in sys.modules:
        return sys.modules[module_name]
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


def find_page(filename: str) -> Path:
    matches = list(ROOT.rglob(filename))
    if not matches:
        raise FileNotFoundError(f"Cannot find '{filename}' under {ROOT}")
    return sorted(matches, key=lambda p: len(p.parts))[0]


log_symptoms = load_page("page_log_symptoms",  find_page("log_symptoms.py"))
dashboard    = load_page("page_dashboard",      find_page("dashboard.py"))
ai_insights  = load_page("page_ai_insights",   find_page("ai_insights.py"))
chat         = load_page("page_chat",           find_page("chat.py"))

PAGES = {
    "📋 Log Symptoms":      log_symptoms,
    "📊 Dashboard":         dashboard,
    "🤖 AI Insights":       ai_insights,
    "💬 Chat with My Data": chat,
}

with st.sidebar:
    st.markdown("""
    <div class="sidebar-logo">
        <span class="logo-icon">⬡</span>
        <span class="logo-text">CareTrack</span>
    </div>
    <div class="sidebar-tagline">Your personal symptom companion</div>
    """, unsafe_allow_html=True)
    st.markdown("---")
    selection = st.radio("Navigate", list(PAGES.keys()), label_visibility="collapsed")
    st.markdown("---")
    st.markdown("""
    <div class="sidebar-disclaimer">
        ⚠️ <strong>Medical Disclaimer</strong><br>
        This app is for informational purposes only. Always consult your
        oncology team before making any medical decisions.
    </div>
    """, unsafe_allow_html=True)

PAGES[selection].render()