import sqlite3
import pandas as pd
from pathlib import Path
from datetime import datetime

DB_PATH = Path("data/symptoms.db")
DB_PATH.parent.mkdir(exist_ok=True)


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS symptom_logs (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            symptom          TEXT    NOT NULL,
            severity         INTEGER NOT NULL CHECK(severity BETWEEN 1 AND 10),
            notes            TEXT,
            days_since_tx    REAL,
            treatment_cycle  INTEGER DEFAULT 1,
            timestamp        TEXT    NOT NULL
        );

        CREATE TABLE IF NOT EXISTS treatment_dates (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            treatment_date   TEXT NOT NULL,
            cycle_number     INTEGER NOT NULL,
            notes            TEXT
        );
        """)


def log_symptom(symptom: str, severity: int, notes: str,
                days_since_tx: float, treatment_cycle: int):
    ts = datetime.now().isoformat()
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO symptom_logs
               (symptom, severity, notes, days_since_tx, treatment_cycle, timestamp)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (symptom, severity, notes, days_since_tx, treatment_cycle, ts),
        )
    return ts


def log_treatment(treatment_date: str, cycle_number: int, notes: str = ""):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO treatment_dates (treatment_date, cycle_number, notes) VALUES (?,?,?)",
            (treatment_date, cycle_number, notes),
        )


def get_all_logs(limit: int = 500) -> pd.DataFrame:
    with get_connection() as conn:
        df = pd.read_sql_query(
            "SELECT * FROM symptom_logs ORDER BY timestamp DESC LIMIT ?",
            conn, params=(limit,)
        )
    if not df.empty:
        df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df


def get_recent_logs(days: int = 14) -> pd.DataFrame:
    cutoff = (pd.Timestamp.now() - pd.Timedelta(days=days)).isoformat()
    with get_connection() as conn:
        df = pd.read_sql_query(
            "SELECT * FROM symptom_logs WHERE timestamp >= ? ORDER BY timestamp ASC",
            conn, params=(cutoff,)
        )
    if not df.empty:
        df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df


def get_treatment_dates() -> pd.DataFrame:
    with get_connection() as conn:
        df = pd.read_sql_query(
            "SELECT * FROM treatment_dates ORDER BY treatment_date ASC", conn
        )
    return df


def delete_log(log_id: int):
    with get_connection() as conn:
        conn.execute("DELETE FROM symptom_logs WHERE id = ?", (log_id,))


def seed_demo_data():
    """Seed realistic 14-day oncology symptom data for demo purposes."""
    import random
    from datetime import timedelta

    # Nausea peaks days 1-3, fatigue lasts longer, pain is episodic
    symptoms_profile = {
        "Nausea": [
            (0.5, 7), (1, 9), (2, 8), (3, 6), (4, 4),
            (5, 3), (6, 2), (7, 2), (8, 1), (9, 1),
            (10, 3), (11, 7), (12, 8), (13, 6),
        ],
        "Fatigue": [
            (0.5, 5), (1, 6), (2, 7), (3, 8), (4, 8),
            (5, 7), (6, 5), (7, 4), (8, 3), (9, 3),
            (10, 4), (11, 6), (12, 7), (13, 7),
        ],
        "Joint Pain": [
            (1, 3), (2, 4), (3, 5), (5, 4), (7, 6),
            (8, 5), (10, 3), (11, 4), (12, 5), (13, 5),
        ],
        "Headache": [
            (1, 4), (2, 3), (4, 5), (6, 3), (9, 4),
            (11, 5), (13, 3),
        ],
        "Appetite Loss": [
            (0.5, 6), (1, 8), (2, 8), (3, 7), (4, 5),
            (5, 4), (6, 3), (7, 2), (10, 4), (11, 6),
            (12, 7), (13, 6),
        ],
    }

    base_time = datetime.now() - timedelta(days=14)
    notes_map = {
        "Nausea": ["Especially after meals", "Dry heaving in morning", "Mild but persistent", ""],
        "Fatigue": ["Can't get out of bed", "Manageable with rest", "Needed 3 naps", ""],
        "Joint Pain": ["Knees and ankles", "Hands stiff in morning", "", "Ibuprofen helped slightly"],
        "Headache": ["Behind eyes", "Tension-type", "", "Woke me up at night"],
        "Appetite Loss": ["Forced myself to eat", "Only managed broth", "Better today", ""],
    }

    with get_connection() as conn:
        count = conn.execute("SELECT COUNT(*) FROM symptom_logs").fetchone()[0]
        if count > 0:
            return  # Already seeded

    for symptom, readings in symptoms_profile.items():
        for (day_offset, base_severity) in readings:
            jitter = random.uniform(-0.5, 0.5)
            severity = max(1, min(10, round(base_severity + jitter)))
            ts = (base_time + timedelta(days=day_offset)).isoformat()
            note = random.choice(notes_map.get(symptom, [""]))
            with get_connection() as conn:
                conn.execute(
                    """INSERT INTO symptom_logs
                       (symptom, severity, notes, days_since_tx, treatment_cycle, timestamp)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (symptom, severity, note, day_offset, 1, ts),
                )

    # Add a second treatment cycle start at day 10
    with get_connection() as conn:
        base_date = (datetime.now() - timedelta(days=14)).strftime("%Y-%m-%d")
        conn.execute(
            "INSERT INTO treatment_dates (treatment_date, cycle_number, notes) VALUES (?,?,?)",
            (base_date, 1, "Cycle 1 — Demo"),
        )