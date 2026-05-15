import os
import json
import pandas as pd
from typing import Optional

# ── LangChain / Groq ─────────────────────────────────────────────────────────
try:
    from langchain_groq import ChatGroq
    from langchain_core.messages import SystemMessage, HumanMessage
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False


SYSTEM_PROMPT = """You are a "Supportive Oncology Data Assistant." Your goal is to help patients
identify patterns in their own self-reported symptom data so they can have more productive
conversations with their medical team.

STRICT GUARDRAILS:
1. DO NOT provide a diagnosis or medical advice.
2. DO NOT suggest changes to medication or treatment.
3. DO NOT use definitive language like "You are experiencing X because of Y."
4. DO use observational language like "The data shows a trend where X occurs after Y."
5. ALWAYS end every summary with exactly this sentence:
   "This summary is for informational purposes. Please share these observations with your oncology nurse or doctor."

When asked to analyze data:
- Identify 'Peak Intensity' windows (e.g., "Nausea appears highest 48–72 hours post-treatment")
- Identify improvements (e.g., "Fatigue levels appear to return toward baseline by day 6")
- Generate 3 specific, actionable questions the patient can bring to their doctor
- Keep language warm, clear, and accessible — no medical jargon without explanation
- Use bullet points and clear sections for readability
"""

CHAT_SYSTEM_PROMPT = """You are a Supportive Oncology Data Assistant reviewing a patient's symptom logs.

Your role: Help the patient understand patterns in THEIR OWN DATA for their next doctor visit.
You have access to the patient's symptom log data provided below.

STRICT GUARDRAILS:
1. DO NOT provide a diagnosis or medical advice.
2. DO NOT suggest changes to medication or treatment.
3. Use observational language only: "The data shows...", "It appears...", "The log suggests..."
4. Keep responses concise and focused on the data.
5. End responses that include analysis with: "Please share these observations with your oncology team."

Stay focused on: which days symptoms were highest, how symptoms have changed over time, patterns relative to treatment days, and what to discuss with the doctor."""


def build_llm(api_key: str) -> Optional[object]:
    """Instantiate a ChatGroq LLM."""
    if not LANGCHAIN_AVAILABLE:
        return None
    try:
        llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            api_key=api_key,
            temperature=0.3,
            max_tokens=1500,
        )
        return llm
    except Exception:
        return None


def dataframe_to_log_text(df: pd.DataFrame) -> str:
    """Convert a symptom DataFrame to a readable text log for the LLM."""
    if df.empty:
        return "No symptom data available."
    lines = ["Symptom | Severity (1-10) | Days Since Treatment | Timestamp | Notes"]
    lines.append("-" * 70)
    for _, row in df.iterrows():
        ts = str(row.get("timestamp", ""))[:16]
        lines.append(
            f"{row['symptom']} | {row['severity']}/10 | Day {row.get('days_since_tx', '?')} | {ts} | {row.get('notes','')}"
        )
    return "\n".join(lines)


def generate_insights(df: pd.DataFrame, api_key: str) -> dict:
    """
    Run the full analysis prompt on symptom data.
    Returns a dict with 'success', 'text', and optionally 'error'.
    """
    if df.empty:
        return {"success": False, "error": "No data to analyze."}

    log_text = dataframe_to_log_text(df)

    prompt = f"""Analyze the following symptom log from a cancer patient undergoing treatment.

SYMPTOM LOG:
{log_text}

Please provide:

## 📈 Peak Intensity Windows
For each symptom, identify when it appears to peak relative to treatment day.

## 📉 Signs of Improvement
Note any symptoms that appear to decrease or return toward baseline.

## ❓ Questions to Ask Your Doctor
Generate exactly 3 specific, actionable questions based on these trends that the patient can bring to their next appointment.

## 🔍 Overall Pattern Summary
A brief 2-3 sentence summary of the overall trend observed in the data.

Remember to end with the required disclaimer."""

    llm = build_llm(api_key)
    if llm is None:
        return {"success": False, "error": "Could not initialize AI model. Check your Groq API key."}

    try:
        messages = [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=prompt)]
        response = llm.invoke(messages)
        return {"success": True, "text": response.content}
    except Exception as e:
        return {"success": False, "error": str(e)}


def chat_with_data(messages_history: list, user_message: str,
                   df: pd.DataFrame, api_key: str) -> dict:
    """
    Multi-turn chat about symptom data.
    messages_history: list of {"role": "user"|"assistant", "content": "..."}
    """
    llm = build_llm(api_key)
    if llm is None:
        return {"success": False, "error": "Could not initialize AI model."}

    log_text = dataframe_to_log_text(df)
    system_with_data = CHAT_SYSTEM_PROMPT + f"\n\nPATIENT SYMPTOM DATA:\n{log_text}"

    lc_messages = [SystemMessage(content=system_with_data)]
    for m in messages_history[-10:]:  # keep last 10 turns to manage context
        if m["role"] == "user":
            lc_messages.append(HumanMessage(content=m["content"]))
        else:
            from langchain_core.messages import AIMessage
            lc_messages.append(AIMessage(content=m["content"]))
    lc_messages.append(HumanMessage(content=user_message))

    try:
        response = llm.invoke(lc_messages)
        return {"success": True, "text": response.content}
    except Exception as e:
        return {"success": False, "error": str(e)}