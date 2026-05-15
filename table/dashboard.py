import streamlit as st
import pandas as pd
import sys
from pathlib import Path

# ── load utils by filename, works no matter where they are nested ─────────────
sys.path.insert(0, str(Path(__file__).parent.parent))
from _loader import load_util

db     = load_util("database", "database.py")
charts = load_util("charts",   "charts.py")

get_recent_logs = db.get_recent_logs
seed_demo_data  = db.seed_demo_data
init_db         = db.init_db


def render():
    init_db()

    st.markdown("""
    <div class="page-header">
        <h1>📊 Dashboard</h1>
        <p>Visualize your symptom patterns over the last 14 days.</p>
    </div>
    """, unsafe_allow_html=True)

    col_demo, col_days = st.columns([2, 1])
    with col_demo:
        if st.button("🧪 Load Demo Data (14-day sample)", help="Populate with realistic sample data"):
            seed_demo_data()
            st.success("Demo data loaded! Scroll down to see the charts.")
            st.rerun()
    with col_days:
        days_window = st.selectbox("Window", [7, 14, 21, 30], index=1, label_visibility="collapsed")

    df = get_recent_logs(days=days_window)

    if df.empty:
        st.markdown("""
        <div class="info-box">
            📭 No data for this window. Click <b>Load Demo Data</b> above or log your first symptom in <b>📋 Log Symptoms</b>.
        </div>
        """, unsafe_allow_html=True)
        return

    worst_sym = df.groupby("symptom")["severity"].mean().idxmax()
    worst_sev = df.groupby("symptom")["severity"].mean().max()
    total_logs = len(df)
    unique_syms = df["symptom"].nunique()
    avg_sev = df["severity"].mean()
    peak_day = df.loc[df["severity"].idxmax(), "days_since_tx"] if "days_since_tx" in df.columns else "—"

    st.markdown(f"""
    <div class="metric-row">
        <div class="metric-card">
            <div class="metric-label">Total Logs</div>
            <div class="metric-value">{total_logs}</div>
            <div class="metric-sub">entries this period</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">Avg Severity</div>
            <div class="metric-value">{avg_sev:.1f}</div>
            <div class="metric-sub">across all symptoms</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">Worst Symptom</div>
            <div class="metric-value" style="font-size:1.3rem">{worst_sym}</div>
            <div class="metric-sub">avg {worst_sev:.1f}/10</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">Symptoms Tracked</div>
            <div class="metric-value">{unique_syms}</div>
            <div class="metric-sub">unique symptoms</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">Peak at Day</div>
            <div class="metric-value">{peak_day}</div>
            <div class="metric-sub">post-treatment</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    all_symptoms = sorted(df["symptom"].unique())
    selected = st.multiselect(
        "Filter symptoms", all_symptoms, default=all_symptoms,
        placeholder="Select symptoms to display…"
    )
    df_filtered = df[df["symptom"].isin(selected)] if selected else df

    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        ["📈 Timeline", "📅 Post-Treatment", "🔥 Heatmap", "🕸️ Radar", "📊 Daily Burden"]
    )
    with tab1:
        st.plotly_chart(charts.severity_timeline(df_filtered), use_container_width=True)
        st.caption("Each line shows how severity changed over calendar time.")
    with tab2:
        st.plotly_chart(charts.severity_by_day_post_tx(df_filtered), use_container_width=True)
        st.caption("Aligned to Day 0 = treatment day, revealing when symptoms typically peak.")
    with tab3:
        st.plotly_chart(charts.symptom_heatmap(df_filtered), use_container_width=True)
        st.caption("Darker cells indicate higher average severity on that day.")
    with tab4:
        st.plotly_chart(charts.symptom_radar(df_filtered), use_container_width=True)
        st.caption("Shows the peak (maximum) severity recorded for each symptom.")
    with tab5:
        st.plotly_chart(charts.daily_burden_bar(df_filtered), use_container_width=True)
        st.caption("Stacked bars show the combined symptom burden each day.")

    with st.expander("📄 View Raw Data"):
        display = df_filtered.copy()
        display["timestamp"] = display["timestamp"].dt.strftime("%b %d, %H:%M")
        st.dataframe(display.drop(columns=["id"], errors="ignore"), use_container_width=True)
        st.download_button("⬇️ Download CSV", display.to_csv(index=False),
                           file_name="symptom_log.csv", mime="text/csv")

    st.markdown("""
    <div class="disclaimer-footer">
        These visualizations reflect your self-reported data only and do not constitute medical advice.
        Please share any patterns of concern with your oncology team.
    </div>
    """, unsafe_allow_html=True)