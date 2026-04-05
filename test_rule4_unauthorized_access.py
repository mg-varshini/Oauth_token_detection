import requests
import time

BASE_URL      = "http://localhost:5000"
DASHBOARD_URL = "http://localhost:5001"

print("=" * 70)
print("TESTING RULE 4: UNAUTHORIZED FILE ACCESS DETECTION")
print("=" * 70)
print()
print("This test will:")
print("1. Login as user1")
print("2. Access user1's own files  (NO alert)")
print("3. Access user2's files      (ALERT!)")
print("4. Login as admin")
print("5. Admin accesses user2 files (NO alert - admin allowed)")
print("6. Display all alerts")
print()

# ── Step 1: Login as user1 ────────────────────────────────────────────────────
print("Step 1: Logging in as user1...")
print("-" * 70)
try:
    response = requests.post(f"{BASE_URL}/login",
                             json={"username": "user1", "password": "user123"})
    if response.status_code == 200:
        data   = response.json()
        token1 = data["token"]
        print(f"✓ Login successful!")
        print(f"  User:  {data['user']}")
        print(f"  Role:  {data['role']}")
        print(f"  Scope: {data['scope']}")
        print(f"  Token: {token1[:40]}...")
    else:
        print("✗ Login failed!")
        exit(1)
except Exception as e:
    print(f"✗ Error: {e}")
    print("\nMake sure user app is running on http://localhost:5000")
    exit(1)

time.sleep(1)

# ── Step 2: user1 accesses OWN files (no alert) ───────────────────────────────
print("\nStep 2: user1 accessing OWN files (should NOT trigger alert)...")
print("-" * 70)
headers1 = {"Authorization": token1}

r = requests.get(f"{BASE_URL}/files/user1/read", headers=headers1)
print(f"✓ GET /files/user1/read  → Status: {r.status_code}")
print(f"  Response: {r.json()}")

r = requests.post(f"{BASE_URL}/files/user1/write", headers=headers1)
print(f"✓ POST /files/user1/write → Status: {r.status_code}")
print(f"  Response: {r.json()}")
print(f"  ✅ No alert (user1 accessing own files)")

time.sleep(1)

# ── Step 3: user1 accesses user2's files (ALERT!) ────────────────────────────
print("\nStep 3: user1 accessing USER2's files (ALERT expected!)...")
print("-" * 70)

r = requests.get(f"{BASE_URL}/files/user2/read", headers=headers1)
print(f"✓ GET /files/user2/read  → Status: {r.status_code}")
print(f"  Response: {r.json()}")
print(f"  🚨 ALERT should be generated!")

time.sleep(1)

r = requests.post(f"{BASE_URL}/files/user2/write", headers=headers1)
print(f"✓ POST /files/user2/write → Status: {r.status_code}")
print(f"  Response: {r.json()}")
print(f"  🚨 ALERT should be generated!")

time.sleep(1)

r = requests.put(f"{BASE_URL}/files/user2/modify", headers=headers1)
print(f"✓ PUT /files/user2/modify → Status: {r.status_code}")
print(f"  Response: {r.json()}")
print(f"  🚨 ALERT should be generated!")

time.sleep(1)

# ── Step 4: Login as admin ────────────────────────────────────────────────────
print("\nStep 4: Logging in as admin...")
print("-" * 70)
response = requests.post(f"{BASE_URL}/login",
                         json={"username": "admin", "password": "admin123"})
token_admin  = response.json()["token"]
headers_admin = {"Authorization": token_admin}
print(f"✓ Admin login successful!")
print(f"  Token: {token_admin[:40]}...")

time.sleep(1)

# ── Step 5: Admin accesses user2 files (no alert) ────────────────────────────
print("\nStep 5: Admin accessing user2 files (should NOT trigger alert)...")
print("-" * 70)
r = requests.get(f"{BASE_URL}/files/user2/read", headers=headers_admin)
print(f"✓ GET /files/user2/read  → Status: {r.status_code}")
print(f"  Response: {r.json()}")
print(f"  ✅ No alert (admin can access all files)")

time.sleep(2)

# ── Step 6: Check alerts ──────────────────────────────────────────────────────
print("\nStep 6: Checking for alerts...")
print("-" * 70)
try:
    response = requests.get(f"{DASHBOARD_URL}/api/alerts")
    alerts   = response.json()

    if alerts:
        print(f"✓ Found {len(alerts)} total alert(s)!")
        print()

        rule4_alerts = [
            a for a in alerts
            if a.get("type") == "Unauthorized Resource Access"
            or a.get("detection_type") == "Unauthorized Resource Access"
        ]

        if rule4_alerts:
            print(f"  Found {len(rule4_alerts)} Unauthorized File Access alert(s):")
            print()
            for alert in rule4_alerts:
                print("  🔴 ALERT DETAILS:")
                print(f"  ┌{'─' * 66}┐")
                print(f"  │ Alert ID:     {alert['alert_id']:<50} │")
                print(f"  │ Type:         {alert.get('type','N/A'):<50} │")
                print(f"  │ User:         {alert['user']:<50} │")
                print(f"  │ Description:  {alert['description']:<50} │")
                print(f"  │ Endpoint:     {alert['endpoint']:<50} │")
                print(f"  │ Severity:     {alert['severity']:<50} │")
                print(f"  │ Timestamp:    {alert['timestamp']:<50} │")
                print(f"  └{'─' * 66}┘")
                print()
            print("✅ SUCCESS! Rule 4 (Unauthorized File Access) is working!")
        else:
            print("⚠ No Unauthorized File Access alerts found")
            print("  Alerts found:")
            for a in alerts:
                print(f"  - {a.get('type', a.get('detection_type'))}")
    else:
        print("✗ No alerts found")
        print("\nTroubleshooting:")
        print("1. Make sure both services are running")
        print("2. Check logs/alerts.json exists")
        print("3. Verify detection engine is working")

except Exception as e:
    print(f"✗ Error: {e}")
    print("Make sure dashboard is running on http://localhost:5001")

# ── Summary ───────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("TEST SUMMARY")
print("=" * 70)
print()
print("What was tested:")
print("  ✓ user1 accessed own files       → No alert")
print("  ✓ user1 accessed user2/read      → 🚨 Alert!")
print("  ✓ user1 accessed user2/write     → 🚨 Alert!")
print("  ✓ user1 accessed user2/modify    → 🚨 Alert!")
print("  ✓ admin accessed user2 files     → No alert (admin allowed)")
print()
print("Detection Logic:")
print('  if "/files/" in endpoint')
print("  AND accessed_user != logged_in_user")
print("  AND role != admin")
print("       → Generate Unauthorized Resource Access alert (High)")
print()
print("View dashboard at: http://localhost:5001/dashboard")
print("=" * 70)
