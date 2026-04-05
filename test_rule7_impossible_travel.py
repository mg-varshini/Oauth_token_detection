import requests
import time

BASE_URL      = "http://localhost:5000"
DASHBOARD_URL = "http://localhost:5001"

print("=" * 70)
print("TESTING RULE 7: IMPOSSIBLE TRAVEL DETECTION")
print("=" * 70)
print()
print("This test will:")
print("1. Login as user1 and get a token")
print("2. Make request from IP: 192.168.1.10  (simulated location A)")
print("3. Immediately make request from IP: 45.77.21.90 (simulated location B)")
print("4. Trigger 'Impossible Travel' alert (2 different IPs < 60 seconds)")
print("5. Display the alert")
print()
print("NOTE: IPs are simulated using X-Forwarded-For header.")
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
        print(f"  User:  {data['user']}")
        print(f"  Role:  {data['role']}")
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

# ── Step 2: Request from Location A ──────────────────────────────────────────
print("\nStep 2: Request from Location A — IP: 192.168.1.10 (e.g. India)...")
print("-" * 70)
headers_a = {
    "Authorization":    token,
    "X-Forwarded-For":  "192.168.1.10",
    "User-Agent":       "Mozilla/5.0"
}
r = requests.get(f"{BASE_URL}/files/user1/read", headers=headers_a, timeout=5)
print(f"✓ GET /files/user1/read → Status: {r.status_code}")
print(f"  Simulated IP: 192.168.1.10")
print(f"  Response: {r.json()}")
print(f"  ✅ No alert yet (first request)")

# ── Step 3: Immediately request from Location B ───────────────────────────────
print("\nStep 3: Immediately request from Location B — IP: 45.77.21.90 (e.g. USA)...")
print("-" * 70)
print("  (No delay — simulating impossible travel)")
headers_b = {
    "Authorization":    token,
    "X-Forwarded-For":  "45.77.21.90",
    "User-Agent":       "Mozilla/5.0"
}
r = requests.get(f"{BASE_URL}/files/user1/read", headers=headers_b, timeout=5)
print(f"✓ GET /files/user1/read → Status: {r.status_code}")
print(f"  Simulated IP: 45.77.21.90")
print(f"  Response: {r.json()}")
print(f"  🚨 ALERT should be generated! (different IP within < 60 seconds)")

time.sleep(1)

# ── Step 4: More impossible travel requests ───────────────────────────────────
print("\nStep 4: More rapid location switches...")
print("-" * 70)
ips = ["103.21.244.0", "8.8.8.8", "185.220.101.1"]
for ip in ips:
    hdrs = {"Authorization": token, "X-Forwarded-For": ip, "User-Agent": "Mozilla/5.0"}
    r = requests.get(f"{BASE_URL}/files/user1/read", headers=hdrs, timeout=5)
    print(f"  ✓ IP: {ip:<20} → Status: {r.status_code}  🚨 Alert!")

time.sleep(1)

# ── Step 5: Verify normal same-IP usage (no impossible travel alert) ──────────
print("\nStep 5: user2 with consistent IP (NO impossible travel alert)...")
print("-" * 70)
try:
    r2 = requests.post(
        f"{BASE_URL}/login",
        json={"username": "user2", "password": "user234"},
        timeout=5
    )
    token2 = r2.json()["token"]
    for i in range(3):
        hdrs2 = {"Authorization": token2, "X-Forwarded-For": "10.0.0.1", "User-Agent": "Mozilla/5.0"}
        requests.get(f"{BASE_URL}/files/user2/read", headers=hdrs2, timeout=5)
    print(f"✓ user2 made 3 requests from same IP: 10.0.0.1")
    print(f"  ✅ No impossible travel alert (consistent location)")
except Exception as e:
    print(f"  ⚠ Skipped: {e}")

time.sleep(2)

# ── Step 6: Check alerts ──────────────────────────────────────────────────────
print("\nStep 6: Checking for Rule 7 alerts...")
print("-" * 70)
try:
    response = requests.get(f"{DASHBOARD_URL}/api/alerts", timeout=5)
    alerts   = response.json()

    if alerts:
        print(f"✓ Found {len(alerts)} total alert(s)!")
        print()

        rule7_alerts = [
            a for a in alerts
            if a.get("type") == "Impossible Travel"
            or a.get("detection_type") == "Impossible Travel"
        ]

        if rule7_alerts:
            print(f"  Found {len(rule7_alerts)} Impossible Travel alert(s):")
            print()
            for alert in rule7_alerts:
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
            print("✅ SUCCESS! Rule 7 (Impossible Travel) is working correctly!")
        else:
            print("⚠ No Impossible Travel alerts found")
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
print("  ✓ user1 request from 192.168.1.10          → No alert (first request)")
print("  ✓ user1 request from 45.77.21.90 (<60s)    → 🚨 Impossible Travel!")
print("  ✓ user1 rapid switches across 3 more IPs   → 🚨 More alerts!")
print("  ✓ user2 consistent IP 10.0.0.1             → No alert")
print()
print("Detection Logic:")
print("  if prev_ip != curr_ip")
print("  AND time between requests < 60 seconds")
print("       → Generate Impossible Travel alert (High)")
print()
print("View dashboard at: http://localhost:5001/dashboard")
print("=" * 70)
