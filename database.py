import sqlite3

def init_db():
    conn = sqlite3.connect('crm.db')
    cursor = conn.cursor()

    # Contacts table (added 'address' column)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS contacts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT,
        email TEXT,
        address TEXT,
        company TEXT
    )
    ''')

    # Interaction history table
    cursor.execute('''
CREATE TABLE IF NOT EXISTS interactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    contact_id INTEGER,
    date TEXT,
    type TEXT,         -- Added this column
    notes TEXT,
    FOREIGN KEY(contact_id) REFERENCES contacts(id)
)
''')

    # Reminders table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS reminders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        contact_id INTEGER,
        reminder_date TEXT,
        message TEXT,
        done INTEGER DEFAULT 0,
        FOREIGN KEY(contact_id) REFERENCES contacts(id)
    )
    ''')

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
