import json
from datetime import datetime
import os

LOGS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'logs')
ACTIVITY_LOG_FILE = os.path.join(LOGS_DIR, 'token_activity.json')

def log_activity(token_data, endpoint, method, ip, user_agent, status):
    log_entry = {
        "token": token_data["token"],
        "user": token_data["user"],
        "role": token_data["role"],
        "endpoint": endpoint,
        "method": method,
        "ip": ip,
        "user_agent": user_agent,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": status
    }
    
    logs = []
    if os.path.exists(ACTIVITY_LOG_FILE):
        with open(ACTIVITY_LOG_FILE, 'r') as f:
            try:
                logs = json.load(f)
            except:
                logs = []
    
    logs.append(log_entry)
    
    os.makedirs(LOGS_DIR, exist_ok=True)
    with open(ACTIVITY_LOG_FILE, 'w') as f:
        json.dump(logs, f, indent=2)
    
    return log_entry

def get_activity_logs():
    if os.path.exists(ACTIVITY_LOG_FILE):
        with open(ACTIVITY_LOG_FILE, 'r') as f:
            try:
                return json.load(f)
            except:
                return []
    return []
