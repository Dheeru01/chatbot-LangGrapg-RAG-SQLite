import sqlite3
import time
from config.settings import CACHE_DB_PATH, CACHE_TTL_SECONDS


class Cache:
    def __init__(self):
        self._init_db()

    def _get_conn(self):
        return sqlite3.connect(
            CACHE_DB_PATH,
            check_same_thread=False
        )

    def _init_db(self):
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cache (
                question TEXT PRIMARY KEY,
                answer TEXT,
                created_at INTEGER
            )
        """)
        conn.commit()
        conn.close()

    def get(self, question: str):
        conn = self._get_conn()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT answer, created_at FROM cache WHERE question = ?",
            (question,)
        )
        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        answer, created_at = row
        age = time.time() - created_at

        # TTL expired
        if age > CACHE_TTL_SECONDS:
            self.delete(question)
            return None

        return answer

    def set(self, question: str, answer: str):
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO cache (question, answer, created_at) VALUES (?, ?, ?)",
            (question, answer, int(time.time()))
        )
        conn.commit()
        conn.close()

    def delete(self, question: str):
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM cache WHERE question = ?",
            (question,)
        )
        conn.commit()
        conn.close()

    def clear(self):
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM cache")
        conn.commit()
        conn.close()
