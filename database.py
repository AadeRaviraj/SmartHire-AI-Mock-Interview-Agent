# =========================================================
# database.py
# Handles SQLite operations – save interview data locally.
# =========================================================

import sqlite3
import json
from datetime import datetime

DB_NAME = "storage.db"

# =========================================================
# Function Name : init_db
# Author        : Raviraj Shankar Aade
# Date          : 22/05/2026
# Description   : Creates the interviews table if it does not exist.
# Input         : None
# Output        : None (creates table in storage.db)
# =========================================================
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS interviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            resume_text TEXT,
            duration_minutes INTEGER,
            qa_pairs TEXT,
            completed BOOLEAN
        )
    ''')
    conn.commit()
    conn.close()

# =========================================================
# Function Name : save_interview
# Author        : Raviraj Shankar Aade
# Date          : 22/05/2026
# Description   : Saves one complete interview to the database.
# Input         : resume_text, duration_minutes, qa_pairs_list, completed
# Output        : None
# =========================================================
def save_interview(resume_text, duration_minutes, qa_pairs_list, completed):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    timestamp = datetime.now().isoformat()
    qa_json = json.dumps(qa_pairs_list)
    c.execute('''
        INSERT INTO interviews (timestamp, resume_text, duration_minutes, qa_pairs, completed)
        VALUES (?, ?, ?, ?, ?)
    ''', (timestamp, resume_text, duration_minutes, qa_json, completed))
    conn.commit()
    conn.close()