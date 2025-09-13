import customtkinter as ctk
from crm_ui import CRMApp
from database import init_db  

def main():
    init_db()
    root = ctk.CTk()
    app = CRMApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
