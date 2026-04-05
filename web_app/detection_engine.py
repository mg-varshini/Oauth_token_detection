import json
import os
from datetime import datetime
from collections import defaultdict

LOGS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'logs')
ALERTS_FILE = os.path.join(LOGS_DIR, 'alerts.json')
alert_counter = 1

def generate_alert(token, user, alert_type, description, endpoint, severity):
    global alert_counter
    alert = {
        "alert_id":       f"ALERT{str(alert_counter).zfill(3)}",
        "token":          token,
        "user":           user,
        "detection_type": alert_type,
        "type":           alert_type,
        "description":    description,
        "endpoint":       endpoint,
        "timestamp":      datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "severity":       severity
    }
    alert_counter += 1

    alerts = []
    if os.path.exists(ALERTS_FILE):
        with open(ALERTS_FILE, 'r') as f:
            try:
                alerts = json.load(f)
            except:
                alerts = []

    alerts.append(alert)

    os.makedirs(LOGS_DIR, exist_ok=True)
    with open(ALERTS_FILE, 'w') as f:
        json.dump(alerts, f, indent=2)

    return alert

def analyze_activity(log_entry, all_logs, token_data=None):
    token      = log_entry["token"]
    user       = log_entry["user"]
    endpoint   = log_entry["endpoint"]
    ip         = log_entry["ip"]
    user_agent = log_entry["user_agent"]

    token_logs = [log for log in all_logs if log["token"] == token]

    # Rule 1: Multiple IP Usage
    ips = set(log["ip"] for log in token_logs)
    if len(ips) > 1:
        generate_alert(token, user, "Multiple IP Usage",
                       f"Token used from {len(ips)} different IP addresses",
                       endpoint, "High")

    # Rule 2: High Request Frequency
    if len(token_logs) > 20:
        generate_alert(token, user, "API Abuse",
                       f"Excessive requests detected: {len(token_logs)} requests",
                       endpoint, "Medium")

    # Rule 3: Scope Violation
    if "admin" in endpoint and log_entry["role"] != "admin":
        generate_alert(token, user, "Scope Violation",
                       "User attempted admin endpoint without permission",
                       endpoint, "High")

    # Rule 4: Unauthorized File Access
    if "/files/" in endpoint:
        path_parts   = endpoint.split("/")
        if len(path_parts) > 2:
            accessed_user = path_parts[2]
            if accessed_user != user and log_entry["role"] != "admin":
                generate_alert(token, user, "Unauthorized Resource Access",
                               f"User attempted to access {accessed_user}'s files",
                               endpoint, "High")

    # Rule 5: Suspicious Device Usage
    user_agents = set(log["user_agent"] for log in token_logs)
    if len(user_agents) > 1 and "python" in user_agent.lower():
        generate_alert(token, user, "Access Context Anomaly",
                       "Suspicious device change detected (automated script)",
                       endpoint, "Medium")

    # Rule 6: Abnormal Endpoint Access
    if "/admin/" in endpoint and log_entry["role"] != "admin":
        generate_alert(token, user, "Suspicious Endpoint Access",
                       "Unusual high-privilege endpoint access attempt",
                       endpoint, "High")

    # Rule 7: Impossible Travel
    if len(token_logs) >= 2:
        sorted_logs = sorted(token_logs, key=lambda x: x["timestamp"])
        prev = sorted_logs[-2]
        curr = sorted_logs[-1]
        if prev["ip"] != curr["ip"]:
            try:
                fmt      = "%Y-%m-%d %H:%M:%S"
                t_prev   = datetime.strptime(prev["timestamp"], fmt)
                t_curr   = datetime.strptime(curr["timestamp"], fmt)
                diff_sec = (t_curr - t_prev).total_seconds()
                if 0 < diff_sec < 60:
                    generate_alert(token, user, "Impossible Travel",
                                   f"Token used from {prev['ip']} then {curr['ip']} within {int(diff_sec)}s",
                                   endpoint, "High")
            except Exception:
                pass

    # Rule 8: Token Usage After Expiry
    if token_data is not None:
        try:
            expires_at = datetime.fromisoformat(token_data["expires_at"])
            if datetime.now() > expires_at:
                generate_alert(token, user, "Expired Token Usage",
                               f"Request made with token expired at {token_data['expires_at']}",
                               endpoint, "High")
        except Exception:
            pass

def get_alerts():
    if os.path.exists(ALERTS_FILE):
        with open(ALERTS_FILE, 'r') as f:
            try:
                return json.load(f)
            except:
                return []
    return []
