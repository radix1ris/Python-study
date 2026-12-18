import sqlite3
connection = sqlite3.connect("test_items.db")
cursor = connection.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS items(
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    stock INTEGER NOT NULL
)
""")
connection.commit()
connection.close()
