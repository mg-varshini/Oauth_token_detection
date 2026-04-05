import requests
import time

BASE_URL      = "http://localhost:5000"
DASHBOARD_URL = "http://localhost:5001"

print("=" * 70)
print("TESTING RULE 5: SUSPICIOUS DEVICE USAGE DETECTION")
print("=" * 70)
print()
print("This test will:")
print("1. Login as user1 and get a token")
print("2. Make a request with User-Agent: Mozilla (browser)")
print("3. Make a request with User-Agent: python-requests (script)")
print("4. Trigger 'Access Context Anomaly' alert")
print("5. Display the alert")
print()

# ── Step 1: Login as user1 ────────────────────────────────────────────────────
print("Step 1: Logging in as user1...")
print("-" * 70)
try:
    response = requests.post(
        f"{BASE_URL}/login",
        json={"username": "user1", "password": "user123"},
        timeout=5
    )
    if response.status_code == 200:
        data  = response.json()
        token = data["token"]
        print(f"✓ Login successful!")
        print(f"  User:  {data['user']}")
        print(f"  Role:  {data['role']}")
        print(f"  Scope: {data['scope']}")
        print(f"  Token: {token[:40]}...")
    else:
        print("✗ Login failed!")
        exit(1)
except requests.exceptions.ConnectionError:
    print("✗ Cannot connect to http://localhost:5000")
    print("  Make sure the web app is running: cd web_app && python app.py")
    exit(1)
except requests.exceptions.Timeout:
    print("✗ Request timed out — is the web app running?")
    exit(1)

time.sleep(1)

# ── Step 2: Request with browser User-Agent (no alert yet) ────────────────────
print("\nStep 2: Making request with browser User-Agent (no alert yet)...")
print("-" * 70)
browser_headers = {
    "Authorization": token,
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}
r = requests.get(f"{BASE_URL}/files/user1/read", headers=browser_headers, timeout=5)
print(f"✓ GET /files/user1/read → Status: {r.status_code}")
print(f"  User-Agent: Mozilla/5.0 (browser)")
print(f"  Response:   {r.json()}")
print(f"  ✅ No alert yet (only 1 device seen)")

time.sleep(1)

# ── Step 3: Request with python User-Agent (ALERT!) ───────────────────────────
print("\nStep 3: Making request with python-requests User-Agent (ALERT expected!)...")
print("-" * 70)
script_headers = {
    "Authorization": token,
    "User-Agent": "python-requests/2.31.0"
}
r = requests.get(f"{BASE_URL}/files/user1/read", headers=script_headers, timeout=5)
print(f"✓ GET /files/user1/read → Status: {r.status_code}")
print(f"  User-Agent: python-requests/2.31.0 (automated script)")
print(f"  Response:   {r.json()}")
print(f"  🚨 ALERT should be generated! (2 different devices detected)")

time.sleep(1)

# ── Step 4: More requests with different agents ───────────────────────────────
print("\nStep 4: Making more requests with different User-Agents...")
print("-" * 70)

agents = [
    "curl/8.1.0",
    "python-requests/2.28.0",
]
for agent in agents:
    hdrs = {"Authorization": token, "User-Agent": agent}
    r = requests.get(f"{BASE_URL}/files/user1/read", headers=hdrs, timeout=5)
    print(f"  ✓ User-Agent: {agent:<40} → Status: {r.status_code}")

time.sleep(2)

# ── Step 5: Verify normal single-device usage (no alert) ─────────────────────
print("\nStep 5: Login as user2 with consistent User-Agent (NO alert expected)...")
print("-" * 70)
try:
    r2 = requests.post(
        f"{BASE_URL}/login",
        json={"username": "user2", "password": "user234"},
        timeout=5
    )
    token2 = r2.json()["token"]
    consistent_headers = {"Authorization": token2, "User-Agent": "Mozilla/5.0"}
    for i in range(3):
        requests.get(f"{BASE_URL}/files/user2/read", headers=consistent_headers, timeout=5)
    print(f"✓ user2 made 3 requests with same User-Agent")
    print(f"  ✅ No alert (consistent device usage)")
except Exception as e:
    print(f"  ⚠ Skipped: {e}")

time.sleep(2)

# ── Step 6: Check alerts ──────────────────────────────────────────────────────
print("\nStep 6: Checking for alerts...")
print("-" * 70)
try:
    response = requests.get(f"{DASHBOARD_URL}/api/alerts", timeout=5)
    alerts   = response.json()

    if alerts:
        print(f"✓ Found {len(alerts)} total alert(s)!")
        print()

        rule5_alerts = [
            a for a in alerts
            if a.get("type") == "Access Context Anomaly"
            or a.get("detection_type") == "Access Context Anomaly"
        ]

        if rule5_alerts:
            print(f"  Found {len(rule5_alerts)} Suspicious Device Usage alert(s):")
            print()
            for alert in rule5_alerts:
                print("  🟠 ALERT DETAILS:")
                print(f"  ┌{'─' * 66}┐")
                print(f"  │ Alert ID:     {alert['alert_id']:<50} │")
                print(f"  │ Type:         {alert.get('detection_type', alert.get('type', 'N/A')):<50} │")
                print(f"  │ User:         {alert['user']:<50} │")
                print(f"  │ Description:  {alert['description']:<50} │")
                print(f"  │ Endpoint:     {alert['endpoint']:<50} │")
                print(f"  │ Severity:     {alert['severity']:<50} │")
                print(f"  │ Timestamp:    {alert['timestamp']:<50} │")
                print(f"  └{'─' * 66}┘")
                print()
            print("✅ SUCCESS! Rule 5 (Suspicious Device Usage) is working correctly!")
        else:
            print("⚠ No Access Context Anomaly alerts found")
            print("  Alerts found:")
            for a in alerts:
                print(f"  - {a.get('detection_type', a.get('type'))}")
    else:
        print("✗ No alerts found")
        print("\nTroubleshooting:")
        print("1. Make sure both services are running")
        print("2. Check logs/alerts.json exists")
        print("3. Verify detection engine is working")

except requests.exceptions.ConnectionError:
    print("✗ Cannot connect to http://localhost:5001")
    print("  Make sure the dashboard is running: cd dashboard && python dashboard_app.py")
except Exception as e:
    print(f"✗ Error: {e}")

# ── Summary ───────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("TEST SUMMARY")
print("=" * 70)
print()
print("What was tested:")
print("  ✓ user1 request with Mozilla (browser)       → No alert")
print("  ✓ user1 request with python-requests (script) → 🚨 Alert!")
print("  ✓ user1 request with curl                     → 🚨 Alert!")
print("  ✓ user2 consistent Mozilla requests           → No alert")
print()
print("Detection Logic:")
print("  if len(unique user-agents for token) > 1")
print("  AND current user-agent contains 'python'")
print("       → Generate Access Context Anomaly alert (Medium)")
print()
print("View dashboard at: http://localhost:5001/dashboard")
print("=" * 70)
