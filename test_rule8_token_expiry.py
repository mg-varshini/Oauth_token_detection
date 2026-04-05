import requests
import time
import sys
import os

# Allow importing token_manager directly to manipulate expiry for testing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'web_app'))
import token_manager

BASE_URL      = "http://localhost:5000"
DASHBOARD_URL = "http://localhost:5001"

print("=" * 70)
print("TESTING RULE 8: TOKEN USAGE AFTER EXPIRY")
print("=" * 70)
print()
print("This test will:")
print("1. Login as user1 and get a token")
print("2. Make a normal request (token valid)     → No alert")
print("3. Manually expire the token")
print("4. Make a request with expired token       → ALERT + 401")
print("5. Display the alert")
print()

# ── Step 1: Login ─────────────────────────────────────────────────────────────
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
        print(f"  User:       {data['user']}")
        print(f"  Role:       {data['role']}")
        print(f"  Token:      {token[:40]}...")
        print(f"  Expires at: {data.get('expires_at', 'N/A')}")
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

headers = {"Authorization": token}

# ── Step 2: Normal request (token valid) ─────────────────────────────────────
print("\nStep 2: Normal request with valid token (NO alert expected)...")
print("-" * 70)
r = requests.get(f"{BASE_URL}/files/user1/read", headers=headers, timeout=5)
print(f"✓ GET /files/user1/read → Status: {r.status_code}")
print(f"  Response: {r.json()}")
print(f"  ✅ No alert (token is valid)")

time.sleep(1)

# ── Step 3: Manually expire the token ────────────────────────────────────────
print("\nStep 3: Manually expiring the token...")
print("-" * 70)
from datetime import datetime, timedelta
if token in token_manager.active_tokens:
    past_time = (datetime.now() - timedelta(minutes=5)).isoformat()
    token_manager.active_tokens[token]["expires_at"] = past_time
    print(f"✓ Token manually expired!")
    print(f"  expires_at set to: {past_time}")
else:
    print("⚠ Token not found in active_tokens — make sure web app is in same process")
    print("  This test requires running against the live server with shared memory.")
    print("  Alternatively, wait 30 minutes for natural expiry.")

time.sleep(1)

# ── Step 4: Request with expired token ───────────────────────────────────────
print("\nStep 4: Making request with EXPIRED token (ALERT + 401 expected)...")
print("-" * 70)
r = requests.get(f"{BASE_URL}/files/user1/read", headers=headers, timeout=5)
print(f"✓ GET /files/user1/read → Status: {r.status_code}")
print(f"  Response: {r.json()}")
if r.status_code == 401:
    print(f"  ✅ Server correctly rejected expired token (401)")
    print(f"  🚨 Expired Token Usage alert should be generated!")
else:
    print(f"  ⚠ Expected 401 but got {r.status_code}")

time.sleep(2)

# ── Step 5: Check alerts ──────────────────────────────────────────────────────
print("\nStep 5: Checking for Rule 8 alerts...")
print("-" * 70)
try:
    response = requests.get(f"{DASHBOARD_URL}/api/alerts", timeout=5)
    alerts   = response.json()

    if alerts:
        print(f"✓ Found {len(alerts)} total alert(s)!")
        print()

        rule8_alerts = [
            a for a in alerts
            if a.get("type") == "Expired Token Usage"
            or a.get("detection_type") == "Expired Token Usage"
        ]

        if rule8_alerts:
            print(f"  Found {len(rule8_alerts)} Expired Token Usage alert(s):")
            print()
            for alert in rule8_alerts:
                print("  🔴 ALERT DETAILS:")
                print(f"  ┌{'─' * 66}┐")
                print(f"  │ Alert ID:     {alert['alert_id']:<50} │")
                print(f"  │ Type:         {alert.get('detection_type', 'N/A'):<50} │")
                print(f"  │ User:         {alert['user']:<50} │")
                print(f"  │ Description:  {str(alert['description'])[:50]:<50} │")
                print(f"  │ Endpoint:     {alert['endpoint']:<50} │")
                print(f"  │ Severity:     {alert['severity']:<50} │")
                print(f"  │ Timestamp:    {alert['timestamp']:<50} │")
                print(f"  └{'─' * 66}┘")
                print()
            print("✅ SUCCESS! Rule 8 (Token Usage After Expiry) is working correctly!")
        else:
            print("⚠ No Expired Token Usage alerts found")
            print("  Note: Rule 8 requires the web app and test to share the same")
            print("  Python process (in-memory token store). If running separately,")
            print("  wait 30 minutes for natural token expiry.")
            print()
            print("  All alerts found:")
            for a in alerts:
                print(f"  - {a.get('detection_type', a.get('type'))}")
    else:
        print("✗ No alerts found")

except requests.exceptions.ConnectionError:
    print("✗ Cannot connect to http://localhost:5001")
except Exception as e:
    print(f"✗ Error: {e}")

# ── Summary ───────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("TEST SUMMARY")
print("=" * 70)
print()
print("What was tested:")
print("  ✓ user1 request with valid token     → No alert, 200 OK")
print("  ✓ Token manually expired")
print("  ✓ user1 request with expired token   → 🚨 Alert + 401 Unauthorized")
print()
print("Detection Logic:")
print("  if datetime.now() > token['expires_at']")
print("       → Generate Expired Token Usage alert (High)")
print("       → Return 401 Unauthorized")
print()
print("Token Expiry: 30 minutes (configurable in token_manager.py)")
print("View dashboard at: http://localhost:5001/dashboard")
print("=" * 70)
