import datetime
import threading
import time
from logic import fetch_reminders

def check_reminders(callback_show_popup):
    """Runs in background thread and checks for due reminders"""
    def loop():
        while True:
            now = datetime.date.today().isoformat()
            reminders = fetch_reminders()
            for r in reminders:
                rid, name, text, remind_date, is_done = r
                if remind_date <= now and not is_done:
                    callback_show_popup(rid, name, text, remind_date)
            time.sleep(60)  # check every minute
    threading.Thread(target=loop, daemon=True).start()
