import sqlite3

conn = sqlite3.connect("crm.db")
cursor = conn.cursor()

try:
    cursor.execute("ALTER TABLE interactions ADD COLUMN datetime TEXT DEFAULT (datetime('now','localtime'))")
    print("✅ 'datetime' column added successfully.")
except sqlite3.OperationalError:
    print("⚠️ Column 'datetime' already exists.")

conn.commit()
conn.close()
