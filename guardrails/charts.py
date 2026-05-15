import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# ── Color palette ─────────────────────────────────────────────────────────────
COLORS = {
    "Nausea":        "#fb7185",
    "Fatigue":       "#a78bfa",
    "Joint Pain":    "#fbbf24",
    "Headache":      "#38bdf8",
    "Appetite Loss": "#34d399",
    "Anxiety":       "#f97316",
    "Mouth Sores":   "#e879f9",
    "Neuropathy":    "#60a5fa",
    "Vomiting":      "#f43f5e",
    "Insomnia":      "#818cf8",
    "Other":         "#94a3b8",
}

PLOTLY_LAYOUT = dict(
    font_family="DM Sans",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    margin=dict(l=12, r=12, t=36, b=12),
    legend=dict(
        orientation="h",
        yanchor="bottom", y=1.02,
        xanchor="right", x=1,
        bgcolor="rgba(255,255,255,0.8)",
        bordercolor="#e2e8f0",
        borderwidth=1,
    ),
    xaxis=dict(gridcolor="#f1f5f9", linecolor="#e2e8f0"),
    yaxis=dict(gridcolor="#f1f5f9", linecolor="#e2e8f0", range=[0, 10.5]),
)


def _color(symptom: str) -> str:
    return COLORS.get(symptom, "#94a3b8")


def severity_timeline(df: pd.DataFrame) -> go.Figure:
    """Line chart of severity over time, one line per symptom."""
    fig = go.Figure()
    for symptom, grp in df.groupby("symptom"):
        grp = grp.sort_values("timestamp")
        fig.add_trace(go.Scatter(
            x=grp["timestamp"], y=grp["severity"],
            mode="lines+markers",
            name=symptom,
            line=dict(color=_color(symptom), width=2.5, shape="spline"),
            marker=dict(size=7, color=_color(symptom), line=dict(color="white", width=1.5)),
            hovertemplate=f"<b>{symptom}</b><br>Severity: %{{y}}/10<br>%{{x|%b %d, %H:%M}}<extra></extra>",
        ))
    fig.update_layout(
        title="Symptom Severity Over Time",
        xaxis_title="Date",
        yaxis_title="Severity (1–10)",
        **PLOTLY_LAYOUT,
    )
    return fig


def severity_by_day_post_tx(df: pd.DataFrame) -> go.Figure:
    """Average severity per day post-treatment for each symptom."""
    if "days_since_tx" not in df.columns or df["days_since_tx"].isna().all():
        return go.Figure()
    grouped = (
        df.groupby(["days_since_tx", "symptom"])["severity"]
        .mean()
        .reset_index()
    )
    fig = go.Figure()
    for symptom, grp in grouped.groupby("symptom"):
        grp = grp.sort_values("days_since_tx")
        fig.add_trace(go.Scatter(
            x=grp["days_since_tx"], y=grp["severity"],
            mode="lines+markers",
            name=symptom,
            line=dict(color=_color(symptom), width=2.5, shape="spline"),
            marker=dict(size=8, color=_color(symptom), line=dict(color="white", width=1.5)),
            fill="tozeroy",
            fillcolor=_color(symptom).replace(")", ", 0.07)").replace("rgb(", "rgba("),
            hovertemplate=f"<b>{symptom}</b><br>Avg Severity: %{{y:.1f}}/10<br>Day %{{x}} post-treatment<extra></extra>",
        ))
    fig.update_layout(
        title="Average Severity by Day Post-Treatment",
        xaxis_title="Days Since Treatment",
        yaxis_title="Avg Severity (1–10)",
        **PLOTLY_LAYOUT,
    )
    return fig


def symptom_heatmap(df: pd.DataFrame) -> go.Figure:
    """Heatmap of severity: symptoms × date."""
    if df.empty:
        return go.Figure()
    df2 = df.copy()
    df2["date"] = df2["timestamp"].dt.date
    pivot = df2.groupby(["symptom", "date"])["severity"].mean().unstack(fill_value=0)
    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=[str(c) for c in pivot.columns],
        y=list(pivot.index),
        colorscale=[
            [0.0, "#f0fdf4"],
            [0.3, "#fef9c3"],
            [0.6, "#fed7aa"],
            [1.0, "#fca5a5"],
        ],
        zmin=0, zmax=10,
        hovertemplate="<b>%{y}</b><br>Date: %{x}<br>Avg Severity: %{z:.1f}/10<extra></extra>",
        colorbar=dict(title="Severity", tickvals=[0, 3, 6, 10]),
    ))
    fig.update_layout(
        title="Symptom Heatmap by Day",
        xaxis=dict(tickangle=-30, gridcolor="rgba(0,0,0,0)"),
        yaxis=dict(gridcolor="rgba(0,0,0,0)"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_family="DM Sans",
        margin=dict(l=12, r=12, t=36, b=48),
    )
    return fig


def symptom_radar(df: pd.DataFrame) -> go.Figure:
    """Radar chart of peak severity per symptom."""
    if df.empty:
        return go.Figure()
    peak = df.groupby("symptom")["severity"].max().reset_index()
    categories = list(peak["symptom"]) + [peak["symptom"].iloc[0]]
    values = list(peak["severity"]) + [peak["severity"].iloc[0]]
    fig = go.Figure(go.Scatterpolar(
        r=values, theta=categories,
        fill="toself",
        fillcolor="rgba(20,184,166,0.15)",
        line=dict(color="#14b8a6", width=2),
        marker=dict(color="#14b8a6", size=8),
    ))
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 10], gridcolor="#e2e8f0"),
            angularaxis=dict(gridcolor="#e2e8f0"),
            bgcolor="rgba(0,0,0,0)",
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        font_family="DM Sans",
        title="Peak Severity by Symptom",
        margin=dict(l=40, r=40, t=48, b=40),
    )
    return fig


def daily_burden_bar(df: pd.DataFrame) -> go.Figure:
    """Stacked bar of total symptom burden per day."""
    if df.empty:
        return go.Figure()
    df2 = df.copy()
    df2["date"] = df2["timestamp"].dt.date.astype(str)
    fig = go.Figure()
    for symptom, grp in df2.groupby("symptom"):
        daily = grp.groupby("date")["severity"].sum().reset_index()
        fig.add_trace(go.Bar(
            x=daily["date"], y=daily["severity"],
            name=symptom,
            marker_color=_color(symptom),
            hovertemplate=f"<b>{symptom}</b><br>Burden: %{{y}}<br>Date: %{{x}}<extra></extra>",
        ))
    fig.update_layout(
        barmode="stack",
        title="Daily Symptom Burden (Stacked)",
        xaxis_title="Date",
        yaxis_title="Cumulative Severity",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_family="DM Sans",
        legend=PLOTLY_LAYOUT["legend"],
        margin=dict(l=12, r=12, t=36, b=12),
        xaxis=dict(tickangle=-30),
    )
    return fig