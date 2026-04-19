import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "securevault.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS detections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_file TEXT,
            line_no INTEGER,
            detected_text TEXT,
            masked_text TEXT,
            credential_type TEXT,
            regex_hit INTEGER,
            ner_hit INTEGER,
            llm_hit INTEGER,
            risk_score INTEGER,
            risk_level TEXT,
            timestamp TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scan_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            file_type TEXT,
            total_lines INTEGER,
            threats_found INTEGER,
            high_risk INTEGER,
            medium_risk INTEGER,
            low_risk INTEGER,
            scan_time TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_detection(data: dict):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO detections (source_file, line_no, detected_text, masked_text,
        credential_type, regex_hit, ner_hit, llm_hit, risk_score, risk_level, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["source_file"], data["line_no"], data["detected_text"], data["masked_text"],
        data["credential_type"], data["regex_hit"], data["ner_hit"], data["llm_hit"],
        data["risk_score"], data["risk_level"], datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))
    conn.commit()
    conn.close()

def save_scan_history(data: dict):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO scan_history (filename, file_type, total_lines, threats_found,
        high_risk, medium_risk, low_risk, scan_time)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["filename"], data["file_type"], data["total_lines"], data["threats_found"],
        data["high_risk"], data["medium_risk"], data["low_risk"],
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))
    conn.commit()
    conn.close()

def get_all_detections():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM detections ORDER BY timestamp DESC")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

def get_scan_history():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM scan_history ORDER BY scan_time DESC")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

def get_stats():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as total FROM detections")
    total = cursor.fetchone()["total"]
    cursor.execute("SELECT COUNT(*) as high FROM detections WHERE risk_level='HIGH'")
    high = cursor.fetchone()["high"]
    cursor.execute("SELECT COUNT(*) as medium FROM detections WHERE risk_level='MEDIUM'")
    medium = cursor.fetchone()["medium"]
    cursor.execute("SELECT COUNT(*) as low FROM detections WHERE risk_level='LOW'")
    low = cursor.fetchone()["low"]
    cursor.execute("SELECT credential_type, COUNT(*) as count FROM detections GROUP BY credential_type")
    by_type = [dict(row) for row in cursor.fetchall()]
    cursor.execute("SELECT source_file, COUNT(*) as count FROM detections GROUP BY source_file")
    by_file = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return {"total": total, "high": high, "medium": medium, "low": low,
            "by_type": by_type, "by_file": by_file}

def clear_all():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM detections")
    cursor.execute("DELETE FROM scan_history")
    conn.commit()
    conn.close()
