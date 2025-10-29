# utils.py
import re, time, psutil
from datetime import datetime, timedelta
from config import ADMIN_IDS
from database import get_conn

start_time = time.time()

def mask_sensitive(text: str) -> str:
    return re.sub(r'(password|token|key|sk-)[^,\s]+', r'\1[MASKED]', text, flags=re.IGNORECASE)

def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS

def get_bot_status() -> str:
    uptime = time.time() - start_time
    cpu = psutil.cpu_percent()
    mem = psutil.virtual_memory().percent
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM users"); users = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM chat_history"); msgs = c.fetchone()[0]
    conn.close()
    return f"Uptime: {uptime / 3600:.2f}h\nUsers: {users}\nMessages: {msgs}\nCPU: {cpu}%\nRAM: {mem}%"