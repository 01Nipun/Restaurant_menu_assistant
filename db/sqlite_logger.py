"""
SQLite Accuracy Logging Database.
Stores all accuracy metrics, validation results, and user feedback.
Schema matches the mandatory project requirements exactly.
"""

import sqlite3
import json
from datetime import datetime
from config import SQLITE_DB_PATH


class AccuracyLogger:
    def __init__(self, db_path=SQLITE_DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _get_conn(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS accuracy_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                query TEXT NOT NULL,
                response TEXT NOT NULL,
                faithfulness_score FLOAT,
                relevance_score FLOAT,
                confidence_level TEXT,
                user_rating INTEGER,
                sources_used TEXT,
                validation_result TEXT,
                source_coverage FLOAT,
                overall_accuracy FLOAT,
                use_case TEXT DEFAULT 'restaurant_menu_qa'
            )
        ''')
        conn.commit()
        conn.close()

    def log_response(self, query, response, faithfulness_score, relevance_score,
                     confidence_level, sources_used, validation_result,
                     source_coverage, overall_accuracy):
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO accuracy_logs
            (timestamp, query, response, faithfulness_score, relevance_score,
             confidence_level, sources_used, validation_result, source_coverage,
             overall_accuracy, use_case)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            datetime.now().isoformat(), query, response,
            faithfulness_score, relevance_score, confidence_level,
            json.dumps(sources_used), validation_result,
            source_coverage, overall_accuracy, 'restaurant_menu_qa'
        ))
        conn.commit()
        log_id = cursor.lastrowid
        conn.close()
        return log_id

    def update_user_rating(self, log_id, rating):
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE accuracy_logs SET user_rating = ? WHERE id = ?',
            (rating, log_id)
        )
        conn.commit()
        conn.close()

    def get_average_metrics(self):
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT
                COALESCE(AVG(faithfulness_score), 0),
                COALESCE(AVG(relevance_score), 0),
                COALESCE(AVG(overall_accuracy), 0),
                COALESCE(AVG(user_rating), 0),
                COUNT(*)
            FROM accuracy_logs
        ''')
        row = cursor.fetchone()
        conn.close()
        return {
            "avg_faithfulness": round(row[0], 1),
            "avg_relevance": round(row[1], 1),
            "avg_accuracy": round(row[2], 1),
            "avg_user_rating": round(row[3], 1),
            "total_queries": row[4]
        }

    def get_recent_logs(self, limit=20):
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute(
            'SELECT * FROM accuracy_logs ORDER BY timestamp DESC LIMIT ?',
            (limit,)
        )
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        conn.close()
        return [dict(zip(columns, row)) for row in rows]