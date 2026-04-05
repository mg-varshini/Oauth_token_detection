import requests
import time
import json

BASE_URL = "http://localhost:5000"
DASHBOARD_URL = "http://localhost:5001"

print("=" * 70)
print("OAUTH TOKEN ABUSE DETECTION - ALERT SYSTEM DEMONSTRATION")
print("=" * 70)
print()
print("This demo will:")
print("1. Generate various types of security alerts")
print("2. Show alerts being stored in logs/alerts.json")
print("3. Display alerts on the dashboard in real-time")
print()
print("Make sure both services are running:")
print("  - User App: http://localhost:5000")
print("  - Dashboard: http://localhost:5001/dashboard")
print()
input("Press Enter to start the demonstration...")

def print_section(title):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)

def login(username, password):
    response = requests.post(f"{BASE_URL}/login", 
                            json={"username": username, "password": password})
    if response.status_code == 200:
        data = response.json()
        print(f"✓ Logged in as {username}")
        print(f"  Token: {data['token'][:30]}...")
        return data['token']
    else:
        print(f"✗ Login failed for {username}")
        return None

def make_request(endpoint, token, method="GET"):
    headers = {"Authorization": token}
    
    if method == "GET":
        response = requests.get(f"{BASE_URL}{endpoint}", headers=headers)
    elif method == "POST":
        response = requests.post(f"{BASE_URL}{endpoint}", headers=headers)
    elif method == "DELETE":
        response = requests.delete(f"{BASE_URL}{endpoint}", headers=headers)
    
    return response

def check_alerts():
    try:
        response = requests.get(f"{DASHBOARD_URL}/api/alerts")
        if response.status_code == 200:
            alerts = response.json()
            return alerts
        return []
    except:
        return []

def display_alerts(alerts):
    if not alerts:
        print("  No alerts yet")
        return
    
    print(f"\n  Total Alerts: {len(alerts)}")
    print("\n  Recent Alerts:")
    print("  " + "-" * 66)
    for alert in alerts[-5:]:
        severity_icon = "🔴" if alert['severity'] == "High" else "🟠" if alert['severity'] == "Medium" else "🟡"
        print(f"  {severity_icon} [{alert['alert_id']}] {alert['type']}")
        print(f"     User: {alert['user']} | Endpoint: {alert['endpoint']}")
        print(f"     Severity: {alert['severity']} | Time: {alert['timestamp']}")
        print()

# Test 1: Scope Violation
print_section("TEST 1: Triggering Scope Violation Alert")
print("\nScenario: Regular user tries to access admin endpoint")
print("Expected Alert: Scope Violation (High Severity)")
print()

user1_token = login("user1", "user123")
if user1_token:
    print("\nAttempting to access admin endpoint...")
    response = make_request("/admin/delete-user", user1_token, "DELETE")
    print(f"Response Status: {response.status_code}")
    
    time.sleep(1)
    alerts = check_alerts()
    display_alerts(alerts)

time.sleep(2)

# Test 2: Unauthorized File Access
print_section("TEST 2: Triggering Unauthorized File Access Alert")
print("\nScenario: user1 tries to access user2's files")
print("Expected Alert: Unauthorized Resource Access (High Severity)")
print()

if user1_token:
    print("Attempting to access user2's files...")
    response = make_request("/files/user2/read", user1_token, "GET")
    print(f"Response Status: {response.status_code}")
    
    time.sleep(1)
    alerts = check_alerts()
    display_alerts(alerts)

time.sleep(2)

# Test 3: High Request Frequency
print_section("TEST 3: Triggering API Abuse Alert")
print("\nScenario: Making 25 rapid requests")
print("Expected Alert: API Abuse (Medium Severity)")
print()

user2_token = login("user2", "user234")
if user2_token:
    print("Making 25 rapid requests...")
    for i in range(25):
        make_request("/files/user2/read", user2_token, "GET")
        if (i + 1) % 5 == 0:
            print(f"  Progress: {i + 1}/25 requests")
    
    time.sleep(1)
    alerts = check_alerts()
    display_alerts(alerts)

time.sleep(2)

# Test 4: Multiple Detection Rules
print_section("TEST 4: Triggering Multiple Alerts")
print("\nScenario: user1 performs multiple suspicious actions")
print("Expected: Multiple alerts with different types")
print()

if user1_token:
    print("1. Accessing admin dashboard...")
    make_request("/admin/dashboard", user1_token, "GET")
    time.sleep(0.5)
    
    print("2. Accessing all files endpoint...")
    make_request("/admin/all-files", user1_token, "GET")
    time.sleep(0.5)
    
    print("3. Attempting to delete user...")
    make_request("/admin/delete-user", user1_token, "DELETE")
    
    time.sleep(1)
    alerts = check_alerts()
    display_alerts(alerts)

time.sleep(2)

# Final Summary
print_section("ALERT SYSTEM DEMONSTRATION COMPLETE")

alerts = check_alerts()
print(f"\n✓ Total Alerts Generated: {len(alerts)}")

# Count by severity
high = sum(1 for a in alerts if a['severity'] == 'High')
medium = sum(1 for a in alerts if a['severity'] == 'Medium')
low = sum(1 for a in alerts if a['severity'] == 'Low')

print(f"\nAlerts by Severity:")
print(f"  🔴 High:   {high}")
print(f"  🟠 Medium: {medium}")
print(f"  🟡 Low:    {low}")

# Count by type
types = {}
for alert in alerts:
    alert_type = alert['type']
    types[alert_type] = types.get(alert_type, 0) + 1

print(f"\nAlerts by Type:")
for alert_type, count in types.items():
    print(f"  • {alert_type}: {count}")

print("\n" + "=" * 70)
print("VERIFICATION STEPS")
print("=" * 70)
print("\n1. Check logs/alerts.json file:")
print("   - File should contain all generated alerts")
print("   - Each alert has unique alert_id")
print("   - Alerts include severity, type, and timestamp")

print("\n2. View Dashboard at http://localhost:5001/dashboard:")
print("   - System Statistics panel shows alert count")
print("   - Recent Alerts table displays all alerts")
print("   - Alerts are color-coded by severity")
print("   - Dashboard auto-refreshes every 5 seconds")

print("\n3. Alert Storage Location:")
print("   - File: logs/alerts.json")
print("   - Format: JSON array of alert objects")

print("\n4. API Endpoints:")
print("   - GET /api/alerts - Returns all alerts")
print("   - GET /api/statistics - Returns system stats")
print("   - GET /api/activity - Returns recent activity")

print("\n" + "=" * 70)
print("ALERT WORKFLOW SUMMARY")
print("=" * 70)
print("""
1. User makes API request
   ↓
2. Middleware validates token and logs activity
   ↓
3. Detection engine analyzes the request
   ↓
4. If suspicious behavior detected:
   - Alert generated with unique ID
   - Alert stored in logs/alerts.json
   - Alert includes: type, severity, timestamp
   ↓
5. Dashboard fetches alerts via /api/alerts
   ↓
6. Alerts displayed in real-time table
   ↓
7. Color-coded by severity (Red/Orange/Yellow)
""")

print("\n" + "=" * 70)
print("NEXT STEPS")
print("=" * 70)
print("\n1. Open Dashboard: http://localhost:5001/dashboard")
print("2. Watch alerts update in real-time")
print("3. Try making more suspicious requests")
print("4. Observe new alerts appearing automatically")
print("\n✓ Alert system is fully functional and connected!")
print("=" * 70)
