import sqlite3

DATABASE = 'wishlist.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS wishes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            price REAL NOT NULL,
            item_url TEXT,
            status TEXT NOT NULL DEFAULT 'В планах'
        )
    ''')
    conn.commit()
    conn.close()