import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "study_assistant.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS quiz_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document TEXT,
            score INTEGER,
            total INTEGER
        )
    """)
    conn.commit()
    conn.close()

def save_quiz_result(document, score, total):
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO quiz_results(document, score, total) VALUES (?, ?, ?)",
        (document, score, total),
    )
    conn.commit()
    conn.close()

def get_stats():
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT COUNT(*), COALESCE(SUM(score),0), COALESCE(SUM(total),0) FROM quiz_results"
    ).fetchone()
    conn.close()
    quizzes, score, total = row
    average = (score / total * 100) if total else 0
    return {"quizzes": quizzes, "average": average, "questions": total}
