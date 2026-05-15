# ⬡ CareTrack-Patient Side-Effect Tracker
A supportive oncology symptom tracker that helps patients identify patterns in self-reported data and prepare for doctor conversations.

---

## 🏗️ Architecture

```
symptom_tracker/
├── app.py                    # Streamlit entry point + sidebar nav
├── requirements.txt
├── data/                     # SQLite DB created here at runtime
│   └── symptoms.db
├── components/
│   └── styles.css            # Global design system (DM Serif + DM Sans)
├── pages/
│   ├── log_symptoms.py       # 📋 Symptom logging form + table
│   ├── dashboard.py          # 📊 5-chart Plotly dashboard
│   ├── ai_insights.py        # 🤖 AI pattern analysis (Groq + LangChain)
│   └── chat.py               # 💬 RAG-style chat with data
└── utils/
    ├── database.py           # SQLite + Pandas data layer
    ├── ai_engine.py          # LangChain + Groq AI logic + guardrails
    └── charts.py             # Plotly chart factory (5 chart types)
```

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
cd symptom_tracker
pip install -r requirements.txt
```

### 2. Get a free Groq API key
Visit https://console.groq.com → create account → API Keys → Create key

### 3. Run the app
```bash
streamlit run app.py
```

### 4. Load demo data
Go to **📊 Dashboard** → click **Load Demo Data** to populate 14 days of
realistic oncology symptom patterns (nausea, fatigue, joint pain, etc.).

---

## 📱 Pages

### 📋 Log Symptoms
- Select symptom from dropdown (11 types + Other)
- Set severity 1–10 with descriptive labels
- Enter days since last treatment and cycle number
- Add free-text notes
- View and delete recent entries

### 📊 Dashboard
- **5 interactive Plotly charts:**
  1. Timeline — severity over calendar time
  2. Post-Treatment — aligned to Day 0 = treatment day
  3. Heatmap — symptoms × date intensity grid
  4. Radar — peak severity per symptom
  5. Daily Burden — stacked cumulative severity bars
- KPI metrics row (total logs, avg severity, worst symptom, peak day)
- Symptom filter, day-window selector, CSV export

### 🤖 AI Insights
- Powered by **Llama 3.3 70B** via **Groq** + **LangChain**
- Analyzes your logs and produces:
  - Peak intensity windows ("Nausea peaks Day 1–2 post-treatment")
  - Signs of improvement ("Fatigue returns to baseline by Day 6")
  - 3 specific questions to ask your doctor
  - Overall pattern summary
- Downloadable report
- **Strict medical guardrails** built into system prompt

### 💬 Chat with My Data
- Multi-turn conversation grounded in your symptom data
- Suggested question buttons for quick access
- Observational language enforced by system prompt
- Remembers the last 10 turns of conversation

---

## 🔒 Medical Guardrails

Every AI response is governed by:
1. **No diagnosis** — never states "you have X."
2. **No treatment advice** — never suggests changing medications
3. **Observational language only** — "the data suggests…", "it appears…"
4. **Mandatory disclaimer** — every analysis ends with the standard safety footer

---

## 🎨 Design System

- **Fonts**: DM Serif Display (headings) + DM Sans (body) + JetBrains Mono (data)
- **Colors**: Deep slate navy sidebar, teal accent (#14b8a6), warm semantic chips
- **Charts**: Custom Plotly theme with transparent backgrounds, spline curves
- **Components**: Metric cards, severity badges, insight boxes, chat bubbles

---

## 🔧 Extending the App

### Add a new symptom type
In `pages/log_symptoms.py`, add to the `SYMPTOMS` list.

### Add a new chart
In `utils/charts.py`, create a new function returning a `go.Figure`, then
import and call it in `pages/dashboard.py`.

### Switch LLM model
In `utils/ai_engine.py`, change the `model` parameter in `build_llm()`.
Compatible Groq models: `llama-3.3-70b-versatile`, `mixtral-8x7b-32768`, `gemma2-9b-it`.

### Add authentication
Wrap `app.py` with `streamlit-authenticator` or deploy behind an auth proxy.


## Contributing
- Contributions are welcome! Whether it's improving the graph schema, enhancing retrieval strategies, adding new data sources, or fixing bugs, feel free to get involved. How to Contribute
- Fork the repository
- Create a feature branch (git checkout -b feature/amazing-improvement)
- Commit your changes (git commit -m 'Add amazing improvement')
- Push to the branch (git push origin feature/amazing-improvement)
- Open a Pull Request
---

## ⚠️ Disclaimer
- This application is for **informational purposes only**. It does not provide
medical advice, diagnosis, or treatment recommendations. Always consult your
oncology team about your symptoms and treatment plan.
