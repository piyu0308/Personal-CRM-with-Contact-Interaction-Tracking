import sqlite3
from datetime import date

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

# ---------------- Create tables ----------------
cursor.execute("""CREATE TABLE IF NOT EXISTS contacts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    phone TEXT,
                    email TEXT)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS interactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    contact_id INTEGER,
                    note TEXT,
                    date TEXT)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS reminders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    contact_id INTEGER,
                    text TEXT,
                    due_date TEXT,
                    is_done INTEGER DEFAULT 0)""")
conn.commit()

# ---------------- Contacts ----------------
def fetch_contacts():
    cursor.execute("SELECT * FROM contacts")
    return cursor.fetchall()

def add_contact(name, phone, email):
    cursor.execute("INSERT INTO contacts (name, phone, email) VALUES (?, ?, ?)", (name, phone, email))
    conn.commit()
    return True

def update_contact(contact_id, name, phone, email):
    cursor.execute("UPDATE contacts SET name=?, phone=?, email=? WHERE id=?", (name, phone, email, contact_id))
    conn.commit()
    return True

def delete_contact(contact_id):
    cursor.execute("DELETE FROM contacts WHERE id=?", (contact_id,))
    conn.commit()
    return True

# ---------------- Interactions ----------------
def fetch_interactions(contact_id=None):
    if contact_id:
        cursor.execute("SELECT note, date FROM interactions WHERE contact_id=?", (contact_id,))
    else:
        cursor.execute("SELECT * FROM interactions")
    return cursor.fetchall()

def add_interaction(contact_id, note):
    cursor.execute("INSERT INTO interactions (contact_id, note, date) VALUES (?, ?, ?)",
                   (contact_id, note, date.today().isoformat()))
    conn.commit()
    return True

# ---------------- Reminders ----------------



def fetch_reminders():
    conn = sqlite3.connect("crm.db")  # open a new connection for this thread
    cursor = conn.cursor()
    cursor.execute("""SELECT r.id, c.name, r.text, r.due_date, r.is_done 
                      FROM reminders r JOIN contacts c ON r.contact_id=c.id""")
    rows = cursor.fetchall()
    conn.close()  # close connection
    return rows

def add_reminder(contact_id, text, due_date):
    cursor.execute("INSERT INTO reminders (contact_id, text, due_date) VALUES (?, ?, ?)",
                   (contact_id, text, due_date))
    conn.commit()
    return True

def mark_reminder_done(reminder_id):
    cursor.execute("UPDATE reminders SET is_done=1 WHERE id=?", (reminder_id,))
    conn.commit()
    return True
