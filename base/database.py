import sqlite3

class Database:
    def __init__(self, db_name="bot_database.db"):
        self.db_name = db_name
        self._create_table()

    def _get_connection(self):
        return sqlite3.connect(self.db_name)

    def _create_table(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                full_name TEXT,
                wins INTEGER DEFAULT 0,
                losses INTEGER DEFAULT 0,
                draws INTEGER DEFAULT 0
            )
        ''')
        conn.commit()
        conn.close()

    def add_user(self, user_id, full_name):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO users (user_id, full_name) VALUES (?, ?)", (user_id, full_name))
        conn.commit()
        conn.close()

    def get_user_count(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users")
        count = cursor.fetchone()[0]
        conn.close()
        return count

    def get_user(self, user_id):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT full_name, wins, losses, draws FROM users WHERE user_id = ?", (user_id,))
        user = cursor.fetchone()
        conn.close()
        return user

    def update_name(self, user_id, new_name):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET full_name = ? WHERE user_id = ?", (new_name, user_id))
        conn.commit()
        conn.close()

    def save_batch_results(self, results):
        conn = self._get_connection()
        cursor = conn.cursor()
        query = "UPDATE users SET wins = wins + ?, losses = losses + ?, draws = draws + ? WHERE user_id = ?"
        cursor.executemany(query, results)
        conn.commit()
        conn.close()

db = Database()