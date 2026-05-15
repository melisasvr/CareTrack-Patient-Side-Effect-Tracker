import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from _loader import load_util

db = load_util("database", "database.py")

log_symptom  = db.log_symptom
get_all_logs = db.get_all_logs
delete_log   = db.delete_log
init_db      = db.init_db

SYMPTOMS = [
    "Nausea", "Fatigue", "Joint Pain", "Headache",
    "Appetite Loss", "Anxiety", "Mouth Sores",
    "Neuropathy", "Vomiting", "Insomnia", "Other",
]

SEVERITY_LABELS = {
    1: "1 — Barely noticeable",   2: "2 — Mild",
    3: "3 — Noticeable",          4: "4 — Somewhat bothersome",
    5: "5 — Moderate",            6: "6 — Quite uncomfortable",
    7: "7 — Difficult to manage", 8: "8 — Severe",
    9: "9 — Very severe",         10: "10 — Worst imaginable",
}


def render():
    init_db()

    st.markdown("""
    <div class="page-header">
        <h1>📋 Log a Symptom</h1>
        <p>Record how you're feeling today. Every entry helps identify patterns.</p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("symptom_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            symptom = st.selectbox("Symptom", SYMPTOMS)
            severity = st.slider("Severity", min_value=1, max_value=10, value=5,
                                 help="1 = barely noticeable, 10 = worst imaginable")
            st.caption(f"📊 {SEVERITY_LABELS[severity]}")
        with col2:
            days_since_tx = st.number_input("Days since last treatment",
                                            min_value=0.0, max_value=30.0, step=0.5, value=1.0)
            treatment_cycle = st.number_input("Treatment cycle #", min_value=1, max_value=20, value=1)
            notes = st.text_area("Notes (optional)",
                                 placeholder="e.g., 'worse after eating', 'started around 2pm'…",
                                 height=90)
        submitted = st.form_submit_button("✚ Log Symptom", use_container_width=True)

    if submitted:
        ts = log_symptom(
            symptom=symptom if symptom != "Other" else notes or "Other",
            severity=severity, notes=notes,
            days_since_tx=days_since_tx, treatment_cycle=treatment_cycle,
        )
        st.success(f"✅ Logged **{symptom}** (severity {severity}/10) at {ts[:16]}")
        st.balloons()

    with st.expander("📖 Severity Scale Guide"):
        for k, v in SEVERITY_LABELS.items():
            color = "#22c55e" if k <= 3 else ("#f59e0b" if k <= 6 else "#ef4444")
            st.markdown(f'<span style="color:{color};font-weight:600;">{v}</span>',
                        unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<div class="card-title">📝 Recent Entries</div>', unsafe_allow_html=True)
    df = get_all_logs(limit=50)

    if df.empty:
        st.markdown("""
        <div class="info-box">
            No entries yet. Use the form above or load demo data from the <b>Dashboard</b> page.
        </div>
        """, unsafe_allow_html=True)
    else:
        display = df[["id","symptom","severity","days_since_tx","treatment_cycle","notes","timestamp"]].copy()
        display["timestamp"] = display["timestamp"].dt.strftime("%b %d, %H:%M")
        display.rename(columns={"id":"ID","symptom":"Symptom","severity":"Severity",
                                 "days_since_tx":"Days Post-Tx","treatment_cycle":"Cycle",
                                 "notes":"Notes","timestamp":"Logged At"}, inplace=True)
        st.dataframe(display.set_index("ID"), use_container_width=True)

        with st.expander("🗑️ Delete an entry"):
            del_id = st.number_input("Enter entry ID to delete", min_value=1, step=1)
            if st.button("Delete"):
                delete_log(int(del_id))
                st.warning(f"Deleted entry #{del_id}")
                st.rerun()

    st.markdown("""
    <div class="disclaimer-footer">
        🩺 This app is for personal tracking only and does not provide medical advice.
    </div>
    """, unsafe_allow_html=True)