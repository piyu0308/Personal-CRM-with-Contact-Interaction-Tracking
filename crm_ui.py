import customtkinter as ctk
from tkinter import ttk
import sqlite3
import tkinter.messagebox as mbox
import datetime
import re
from tkcalendar import Calendar
class CRMApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Modern Personal CRM")
        self.root.geometry("1000x650")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Track the current page
        self.current_page = None

        # Configure style for Treeview
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", rowheight=30, font=("Arial", 12))
        style.configure("Treeview.Heading", font=("Arial", 14, "bold"))
        style.layout("Treeview", [('Treeview.treearea', {'sticky': 'nswe'})])
        style.map('Treeview', background=[('selected', '#2a5b84')])

        # Database setup
        self.db_path = "crm.db"
        self.setup_database()

        # ---------------- Sidebar ----------------
        self.sidebar = ctk.CTkFrame(root, width=220)
        self.sidebar.pack(side="left", fill="y")
        self.create_sidebar()

        # ---------------- Main Area ----------------
        self.main_area = ctk.CTkFrame(root)
        self.main_area.pack(side="right", fill="both", expand=True)

        self.load_dashboard()  # default page
        self.check_reminders() # Start checking for reminders

    def setup_database(self):
        """Ensures all necessary tables exist in the database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Contacts table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                phone TEXT,
                email TEXT,
                address TEXT,
                company TEXT
            )
        """)
        
        # Interactions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY,
                contact_id INTEGER,
                date TEXT,
                type TEXT,
                notes TEXT,
                FOREIGN KEY (contact_id) REFERENCES contacts(id)
            )
        """)
        
        # Reminders table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY,
                contact_id INTEGER,
                reminder_date TEXT,
                message TEXT,
                done INTEGER DEFAULT 0,
                FOREIGN KEY (contact_id) REFERENCES contacts(id)
            )
        """)
        
        conn.commit()
        conn.close()

    # ---------------- Sidebar Buttons ----------------
    def create_sidebar(self):
        buttons = ["Dashboard", "Contacts", "Interactions", "Reminders"]
        for b in buttons:
            btn = ctk.CTkButton(
                self.sidebar, text=b, height=40, corner_radius=10,
                command=lambda b=b: self.load_page(b)
            )
            btn.pack(pady=10, padx=10, fill="x")

    # ---------------- Page Loader ----------------
    def load_page(self, page_name):
        """Loads the specified page and updates the current_page state."""
        for widget in self.main_area.winfo_children():
            widget.destroy()

        self.current_page = page_name

        if page_name == "Dashboard":
            self.load_dashboard()
        elif page_name == "Contacts":
            self.load_contacts_page()
        elif page_name == "Interactions":
            self.load_interactions_page()
        elif page_name == "Reminders":
            self.load_reminders_page()

    # ---------------- Dashboard ----------------
    def load_dashboard(self):
        title = ctk.CTkLabel(self.main_area, text="👋 Welcome to Personal CRM", 
                             font=("Arial", 32, "bold"))
        title.pack(pady=20)

        desc = ctk.CTkLabel(self.main_area, 
            text="Track your Contacts, Interactions and Reminders easily.",
            font=("Arial", 18))
        desc.pack(pady=10)

        stats_frame = ctk.CTkFrame(self.main_area, corner_radius=15)
        stats_frame.pack(pady=30, padx=20, fill="x")

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM contacts")
        total_contacts = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM interactions")
        total_interactions = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM reminders WHERE done=0")
        pending_reminders = cursor.fetchone()[0]
        conn.close()

        contacts_card = ctk.CTkFrame(stats_frame, width=200, height=120, corner_radius=15)
        contacts_card.grid(row=0, column=0, padx=20, pady=20)
        ctk.CTkLabel(contacts_card, text="👤 Contacts", font=("Arial", 20, "bold")).pack(pady=10)
        ctk.CTkLabel(contacts_card, text=f"Total: {total_contacts}", font=("Arial", 16)).pack()

        interactions_card = ctk.CTkFrame(stats_frame, width=200, height=120, corner_radius=15)
        interactions_card.grid(row=0, column=1, padx=20, pady=20)
        ctk.CTkLabel(interactions_card, text="💬 Interactions", font=("Arial", 20, "bold")).pack(pady=10)
        ctk.CTkLabel(interactions_card, text=f"Total: {total_interactions}", font=("Arial", 16)).pack()

        reminders_card = ctk.CTkFrame(stats_frame, width=200, height=120, corner_radius=15)
        reminders_card.grid(row=0, column=2, padx=20, pady=20)
        ctk.CTkLabel(reminders_card, text="⏰ Reminders", font=("Arial", 20, "bold")).pack(pady=10)
        ctk.CTkLabel(reminders_card, text=f"Pending: {pending_reminders}", font=("Arial", 16)).pack()

    # ---------------- Contacts Page ----------------
    def load_contacts_page(self):
        top_frame = ctk.CTkFrame(self.main_area)
        top_frame.pack(pady=10, padx=10, fill="x")

        self.name_var = ctk.StringVar()
        self.phone_var = ctk.StringVar()
        self.email_var = ctk.StringVar()
        self.address_var = ctk.StringVar()
        self.company_var = ctk.StringVar()
        
        ctk.CTkLabel(top_frame, text="Name:", font=("Arial", 14)).grid(row=0, column=0, padx=5, pady=5)
        ctk.CTkEntry(top_frame, textvariable=self.name_var).grid(row=0, column=1, padx=5, pady=5)

        ctk.CTkLabel(top_frame, text="Phone:", font=("Arial", 14)).grid(row=0, column=2, padx=5, pady=5)
        ctk.CTkEntry(top_frame, textvariable=self.phone_var).grid(row=0, column=3, padx=5, pady=5)

        ctk.CTkLabel(top_frame, text="Email:", font=("Arial", 14)).grid(row=1, column=0, padx=5, pady=5)
        ctk.CTkEntry(top_frame, textvariable=self.email_var).grid(row=1, column=1, padx=5, pady=5)

        ctk.CTkLabel(top_frame, text="Address:", font=("Arial", 14)).grid(row=1, column=2, padx=5, pady=5)
        ctk.CTkEntry(top_frame, textvariable=self.address_var).grid(row=1, column=3, padx=5, pady=5)

        ctk.CTkLabel(top_frame, text="Company:", font=("Arial", 14)).grid(row=2, column=0, padx=5, pady=5)
        ctk.CTkEntry(top_frame, textvariable=self.company_var).grid(row=2, column=1, padx=5, pady=5)

        ctk.CTkButton(top_frame, text="Add Contact", command=self.add_contact).grid(row=2, column=2, padx=5, pady=5)
        ctk.CTkButton(top_frame, text="Update Contact", command=self.update_contact).grid(row=2, column=3, padx=5, pady=5)
        ctk.CTkButton(top_frame, text="Delete Contact", command=self.delete_contact).grid(row=2, column=4, padx=5, pady=5)

        self.tree = ttk.Treeview(self.main_area, columns=("ID","Name","Phone","Email","Address","Company"), show="headings")
        self.tree.pack(padx=10, pady=10, fill="both", expand=True)
        for col in ("ID","Name","Phone","Email","Address","Company"):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor="center")

        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)
        self.load_contacts()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def load_contacts(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, phone, email, address, company FROM contacts")
        for row in cursor.fetchall():
            self.tree.insert("", "end", values=row)
        conn.close()

    def add_contact(self):
        name = self.name_var.get().strip()
        phone = self.phone_var.get().strip()
        email = self.email_var.get().strip()
        address = self.address_var.get().strip()
        company = self.company_var.get().strip()

        if not all([name, phone, email, address, company]):
            mbox.showerror("Error", "⚠️ Please fill all fields")
            return
        
        if not phone.isdigit() or len(phone) != 10:
            mbox.showerror("Error", "⚠️ Phone number must be 10 digits and contain only digits")
            return
            
        email_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(email_regex, email):
            mbox.showerror("Error", "⚠️ Invalid email format")
            return

        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO contacts (name, phone, email, address, company) VALUES (?, ?, ?, ?, ?)",
            (name, phone, email, address, company)
        )
        conn.commit()
        conn.close()
        self.load_contacts()
        self.clear_contact_form()
        mbox.showinfo("Success", "✅ Contact added successfully")

    def update_contact(self):
        selected = self.tree.selection()
        if not selected:
            mbox.showerror("Error", "⚠️ Please select a contact to update")
            return
            
        contact_id = self.tree.item(selected[0])["values"][0]
        name = self.name_var.get().strip()
        phone = self.phone_var.get().strip()
        email = self.email_var.get().strip()
        address = self.address_var.get().strip()
        company = self.company_var.get().strip()

        if not all([name, phone, email, address, company]):
            mbox.showerror("Error", "⚠️ Please fill all fields")
            return
        
        if not phone.isdigit() or len(phone) != 10:
            mbox.showerror("Error", "⚠️ Phone number must be 10 digits and contain only digits")
            return
            
        email_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(email_regex, email):
            mbox.showerror("Error", "⚠️ Invalid email format")
            return
            
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE contacts SET name=?, phone=?, email=?, address=?, company=? WHERE id=?",
            (name, phone, email, address, company, contact_id)
        )
        conn.commit()
        conn.close()
        self.load_contacts()
        self.clear_contact_form()
        mbox.showinfo("Success", "✅ Contact updated successfully")

    def delete_contact(self):
        selected = self.tree.selection()
        if not selected:
            mbox.showerror("Error", "⚠️ Please select a contact to delete")
            return
        contact_id = self.tree.item(selected[0])["values"][0]
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM contacts WHERE id=?", (contact_id,))
        conn.commit()
        conn.close()
        self.load_contacts()
        self.clear_contact_form()
        mbox.showinfo("Success", "✅ Contact deleted successfully")

    def on_tree_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0])["values"]
        self.name_var.set(values[1])
        self.phone_var.set(values[2])
        self.email_var.set(values[3])
        self.address_var.set(values[4])
        self.company_var.set(values[5])

    def clear_contact_form(self):
        self.name_var.set("")
        self.phone_var.set("")
        self.email_var.set("")
        self.address_var.set("")
        self.company_var.set("")

    # ---------------- Interactions Page ----------------
    def load_interactions_page(self):
        top_frame = ctk.CTkFrame(self.main_area)
        top_frame.pack(pady=10, padx=10, fill="x")

        self.int_contact_var = ctk.StringVar()
        self.int_date_var = ctk.StringVar()
        
        self.int_date_var.set(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

        self.int_type_var = ctk.StringVar(value="Call")
        self.int_notes_text = ctk.CTkTextbox(top_frame, width=400, height=80)

        ctk.CTkLabel(top_frame, text="Contact ID:", font=("Arial", 14)).grid(row=0, column=0, padx=5, pady=5)
        ctk.CTkEntry(top_frame, textvariable=self.int_contact_var).grid(row=0, column=1, padx=5, pady=5)

        ctk.CTkLabel(top_frame, text="Date & Time:", font=("Arial", 14)).grid(row=0, column=2, padx=5, pady=5)
        ctk.CTkEntry(top_frame, textvariable=self.int_date_var).grid(row=0, column=3, padx=5, pady=5)

        ctk.CTkLabel(top_frame, text="Type:", font=("Arial", 14)).grid(row=1, column=0, padx=5, pady=5)
        ctk.CTkOptionMenu(top_frame, values=["Call","Meeting","Email","Message"], variable=self.int_type_var).grid(row=1, column=1, padx=5, pady=5)

        ctk.CTkLabel(top_frame, text="Notes:", font=("Arial", 14)).grid(row=2, column=0, padx=5, pady=5)
        self.int_notes_text.grid(row=2, column=1, columnspan=3, padx=5, pady=5)

        ctk.CTkButton(top_frame, text="Add Interaction", command=self.add_interaction).grid(row=3, column=1, padx=5, pady=5)
        ctk.CTkButton(top_frame, text="Delete Interaction", command=self.delete_interaction).grid(row=3, column=2, padx=5, pady=5)

        self.int_tree = ttk.Treeview(self.main_area, columns=("ID","ContactID","DateTime","Type","Notes"), show="headings")
        self.int_tree.pack(padx=10, pady=10, fill="both", expand=True)
        for col in ("ID","ContactID","DateTime","Type","Notes"):
            self.int_tree.heading(col, text=col)
            self.int_tree.column(col, width=120, anchor="center")
        self.int_tree.bind("<<TreeviewSelect>>", self.on_int_tree_select)

        self.load_interactions()
    
    # ---------------- Interactions DB ----------------
    def load_interactions(self):
        for i in self.int_tree.get_children():
            self.int_tree.delete(i)

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id, contact_id, date, type, notes FROM interactions")
        for row in cursor.fetchall():
            self.int_tree.insert("", "end", values=row)
        conn.close()

    def add_interaction(self):
        contact_id = self.int_contact_var.get().strip()
        date_val = self.int_date_var.get().strip()
        type_val = self.int_type_var.get()
        notes = self.int_notes_text.get("1.0", "end").strip()

        if not contact_id:
            mbox.showerror("Error", "⚠️ Please enter a Contact ID.")
            return

        if not date_val:
            date_val = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO interactions (contact_id, date, type, notes) VALUES (?, ?, ?, ?)",
            (contact_id, date_val, type_val, notes)
        )
        conn.commit()
        conn.close()

        self.load_interactions()
        self.clear_interaction_form()

        mbox.showinfo("Success", "✅ Interaction added successfully")

    def delete_interaction(self):
        selected = self.int_tree.selection()
        if not selected:
            mbox.showerror("Error", "⚠️ Please select an interaction to delete")
            return
        int_id = self.int_tree.item(selected[0])["values"][0]
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM interactions WHERE id=?", (int_id,))
        conn.commit()
        conn.close()
        self.load_interactions()
        self.clear_interaction_form()
        mbox.showinfo("Success", "✅ Interaction deleted successfully")

    def on_int_tree_select(self, event):
        selected = self.int_tree.selection()
        if selected:
            values = self.int_tree.item(selected[0])["values"]
            self.int_contact_var.set(values[1])
            self.int_date_var.set(values[2])
            self.int_type_var.set(values[3])
            self.int_notes_text.delete("1.0", "end")
            self.int_notes_text.insert("1.0", values[4])

    def clear_interaction_form(self):
        self.int_contact_var.set("")
        self.int_date_var.set(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self.int_type_var.set("Call")
        self.int_notes_text.delete("1.0", "end")

    # ---------------- Reminders Page ----------------
    def load_reminders_page(self):
        top_frame = ctk.CTkFrame(self.main_area)
        top_frame.pack(pady=10, padx=10, fill="x")

        self.rem_contact_var = ctk.StringVar()
        self.rem_message_var = ctk.StringVar()
        self.rem_status_var = ctk.StringVar(value="Pending")

        # Create a string variable to hold the date and time string
        self.rem_date_string_var = ctk.StringVar()
        self.rem_date_string_var.set(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

        ctk.CTkLabel(top_frame, text="Contact ID:", font=("Arial", 14)).grid(row=0, column=0, padx=5, pady=5)
        ctk.CTkEntry(top_frame, textvariable=self.rem_contact_var).grid(row=0, column=1, padx=5, pady=5)

        # Date & Time section with a button for the picker
        ctk.CTkLabel(top_frame, text="Date & Time:", font=("Arial", 14)).grid(row=0, column=2, padx=5, pady=5)
        self.rem_date_display = ctk.CTkLabel(top_frame, textvariable=self.rem_date_string_var, font=("Arial", 12))
        self.rem_date_display.grid(row=0, column=3, padx=5, pady=5)
        ctk.CTkButton(top_frame, text="Select Date & Time", command=self.open_date_time_picker).grid(row=0, column=4, padx=5, pady=5)
        
        ctk.CTkLabel(top_frame, text="Message:", font=("Arial", 14)).grid(row=1, column=0, padx=5, pady=5)
        ctk.CTkEntry(top_frame, textvariable=self.rem_message_var, width=300).grid(row=1, column=1, columnspan=3, padx=5, pady=5)

        ctk.CTkLabel(top_frame, text="Status:", font=("Arial", 14)).grid(row=2, column=0, padx=5, pady=5)
        ctk.CTkOptionMenu(top_frame, values=["Pending","Done"], variable=self.rem_status_var).grid(row=2, column=1, padx=5, pady=5)

        ctk.CTkButton(top_frame, text="Add Reminder", command=self.add_reminder).grid(row=2, column=2, padx=5, pady=5)
        ctk.CTkButton(top_frame, text="Delete Reminder", command=self.delete_reminder).grid(row=2, column=3, padx=5, pady=5)

        self.rem_tree = ttk.Treeview(self.main_area, columns=("ID","ContactID","DateTime","Message","Status"), show="headings")
        self.rem_tree.pack(padx=10, pady=10, fill="both", expand=True)
        for col in ("ID","ContactID","DateTime","Message","Status"):
            self.rem_tree.heading(col, text=col)
            self.rem_tree.column(col, width=150, anchor="center")
        self.rem_tree.bind("<<TreeviewSelect>>", self.on_rem_tree_select)

        self.load_reminders()

    def open_date_time_picker(self):
        """Opens a new window with a calendar and time picker."""
        top = ctk.CTkToplevel(self.root)
        top.title("Select Date and Time")
        top.geometry("300x350")
        top.transient(self.root) # Stay on top of the main window

        # Calendar
        cal = Calendar(top, selectmode='day', date_pattern='y-mm-dd')
        cal.pack(pady=10)

        # Time Entry
        time_frame = ctk.CTkFrame(top)
        time_frame.pack(pady=10)
        ctk.CTkLabel(time_frame, text="Time (HH:MM):").pack(side="left", padx=5)
        time_var = ctk.StringVar(value=datetime.datetime.now().strftime("%H:%M"))
        time_entry = ctk.CTkEntry(time_frame, textvariable=time_var, width=80)
        time_entry.pack(side="left", padx=5)

        def set_datetime():
            try:
                # Get the date from the calendar
                selected_date = cal.get_date()
                # Get the time from the entry field
                selected_time = time_entry.get()
                
                # Combine and format the datetime string
                full_datetime_str = f"{selected_date} {selected_time}:00"
                self.rem_date_string_var.set(full_datetime_str)
                top.destroy()
            except ValueError:
                mbox.showerror("Error", "Invalid time format. Please use HH:MM.")
        
        ctk.CTkButton(top, text="Confirm", command=set_datetime).pack(pady=10)
        
    def load_reminders(self):
        for i in self.rem_tree.get_children():
            self.rem_tree.delete(i)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id, contact_id, reminder_date, message, done FROM reminders")
        for row in cursor.fetchall():
            status = "Pending" if row[4] == 0 else "Done"
            self.rem_tree.insert("", "end", values=(row[0], row[1], row[2], row[3], status))
        conn.close()

    def add_reminder(self):
        if not self.rem_contact_var.get().strip() or not self.rem_date_string_var.get().strip() or not self.rem_message_var.get().strip():
            mbox.showerror("Error", "⚠️ Please fill all fields before adding reminder")
            return
        
        try:
            # We use the string var which is already formatted from the picker
            reminder_date_dt = datetime.datetime.strptime(self.rem_date_string_var.get(), "%Y-%m-%d %H:%M:%S")
        except ValueError:
            mbox.showerror("Error", "Invalid date format. Please use YYYY-MM-DD HH:MM:SS")
            return

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO reminders (contact_id, reminder_date, message, done) VALUES (?, ?, ?, ?)",
            (self.rem_contact_var.get().strip(), self.rem_date_string_var.get().strip(),
             self.rem_message_var.get().strip(), 0 if self.rem_status_var.get()=="Pending" else 1)
        )
        conn.commit()
        conn.close()
        self.load_reminders()
        self.clear_reminder_form()
        mbox.showinfo("Success", "✅ Reminder added successfully")

    def delete_reminder(self):
        selected = self.rem_tree.selection()
        if not selected:
            mbox.showerror("Error", "⚠️ Please select a reminder to delete")
            return
        rem_id = self.rem_tree.item(selected[0])["values"][0]
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM reminders WHERE id=?", (rem_id,))
        conn.commit()
        conn.close()
        self.load_reminders()
        self.clear_reminder_form()
        mbox.showinfo("Success", "✅ Reminder deleted successfully")

    def on_rem_tree_select(self, event):
        selected = self.rem_tree.selection()
        if selected:
            values = self.rem_tree.item(selected[0])["values"]
            self.rem_contact_var.set(values[1])
            self.rem_date_string_var.set(values[2]) # Update the string variable
            self.rem_message_var.set(values[3])
            self.rem_status_var.set(values[4])

    def clear_reminder_form(self):
        self.rem_contact_var.set("")
        self.rem_date_string_var.set(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self.rem_message_var.set("")
        self.rem_status_var.set("Pending")

    # ---------------- Reminder Alert System ----------------
    def check_reminders(self):
        """Periodically checks for due reminders and shows alerts."""
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, message, contact_id FROM reminders WHERE reminder_date <= ? AND done=0", (now,))
        due_reminders = cursor.fetchall()
        
        for reminder in due_reminders:
            rem_id, message, contact_id = reminder
            mbox.showinfo("Reminder Alert", f"⏰ Reminder for Contact ID {contact_id}:\n\n{message}")
            
            cursor.execute("UPDATE reminders SET done=1 WHERE id=?", (rem_id,))
            conn.commit()
            
            # Only reload the reminders page if it's the currently active page
            if self.current_page == "Reminders":
                self.load_reminders()
        
        conn.close()
        # Schedule the next check in 60 seconds (60000 milliseconds)
        self.root.after(60000, self.check_reminders)

# ---------------- Main ----------------
if __name__ == "__main__":
    root = ctk.CTk()
    app = CRMApp(root)
    root.mainloop()
