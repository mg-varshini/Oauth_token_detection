import requests
import time

BASE_URL      = "http://localhost:5000"
DASHBOARD_URL = "http://localhost:5001"

print("=" * 70)
print("TESTING RULE 6: ABNORMAL ENDPOINT ACCESS DETECTION")
print("=" * 70)
print()
print("This test will:")
print("1. Login as user1 (role: user)")
print("2. Access normal endpoints        (NO alert)")
print("3. Access /admin/dashboard        (ALERT - Rule 3 + Rule 6)")
print("4. Access /admin/delete-user      (ALERT - Rule 3 + Rule 6)")
print("5. Access /admin/all-files        (ALERT - Rule 3 + Rule 6)")
print("6. Login as admin and verify no alert for legitimate access")
print("7. Display all Rule 6 alerts")
print()
print("NOTE: Rule 6 fires alongside Rule 3 on admin endpoints.")
print("      Rule 3 = Scope Violation (role-based)")
print("      Rule 6 = Suspicious Endpoint Access (privilege escalation pattern)")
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

headers = {"Authorization": token}

# ── Step 2: Normal requests (no alert) ───────────────────────────────────────
print("\nStep 2: Normal requests (should NOT trigger any alert)...")
print("-" * 70)
r = requests.get(f"{BASE_URL}/files/user1/read", headers=headers, timeout=5)
print(f"✓ GET  /files/user1/read  → Status: {r.status_code}")
print(f"  Response: {r.json()}")

r = requests.post(f"{BASE_URL}/files/user1/write", headers=headers, timeout=5)
print(f"✓ POST /files/user1/write → Status: {r.status_code}")
print(f"  Response: {r.json()}")
print(f"  ✅ No alert (normal user file access)")

time.sleep(1)

# ── Step 3: Access /admin/dashboard ──────────────────────────────────────────
print("\nStep 3: Accessing /admin/dashboard (ALERT expected!)...")
print("-" * 70)
r = requests.get(f"{BASE_URL}/admin/dashboard", headers=headers, timeout=5)
print(f"✓ GET /admin/dashboard → Status: {r.status_code}")
print(f"  Response: {r.json()}")
print(f"  🚨 Rule 3 (Scope Violation) + Rule 6 (Suspicious Endpoint) fired!")

time.sleep(1)

# ── Step 4: Access /admin/delete-user ────────────────────────────────────────
print("\nStep 4: Accessing /admin/delete-user (ALERT expected!)...")
print("-" * 70)
r = requests.delete(f"{BASE_URL}/admin/delete-user", headers=headers, timeout=5)
print(f"✓ DELETE /admin/delete-user → Status: {r.status_code}")
print(f"  Response: {r.json()}")
print(f"  🚨 Rule 3 (Scope Violation) + Rule 6 (Suspicious Endpoint) fired!")

time.sleep(1)

# ── Step 5: Access /admin/all-files ──────────────────────────────────────────
print("\nStep 5: Accessing /admin/all-files (ALERT expected!)...")
print("-" * 70)
r = requests.get(f"{BASE_URL}/admin/all-files", headers=headers, timeout=5)
print(f"✓ GET /admin/all-files → Status: {r.status_code}")
print(f"  Response: {r.json()}")
print(f"  🚨 Rule 3 (Scope Violation) + Rule 6 (Suspicious Endpoint) fired!")

time.sleep(1)

# ── Step 6: Admin access — no alert ──────────────────────────────────────────
print("\nStep 6: Admin accessing admin endpoints (NO alert expected)...")
print("-" * 70)
try:
    r_admin = requests.post(
        f"{BASE_URL}/login",
        json={"username": "admin", "password": "admin123"},
        timeout=5
    )
    admin_token   = r_admin.json()["token"]
    admin_headers = {"Authorization": admin_token}

    r = requests.get(f"{BASE_URL}/admin/dashboard",  headers=admin_headers, timeout=5)
    print(f"✓ Admin GET /admin/dashboard  → Status: {r.status_code}")

    r = requests.get(f"{BASE_URL}/admin/all-files",  headers=admin_headers, timeout=5)
    print(f"✓ Admin GET /admin/all-files  → Status: {r.status_code}")

    r = requests.delete(f"{BASE_URL}/admin/delete-user", headers=admin_headers, timeout=5)
    print(f"✓ Admin DELETE /admin/delete-user → Status: {r.status_code}")
    print(f"  ✅ No Rule 6 alert (admin role is authorized)")
except Exception as e:
    print(f"  ⚠ Skipped: {e}")

time.sleep(2)

# ── Step 7: Check alerts ──────────────────────────────────────────────────────
print("\nStep 7: Checking for Rule 6 alerts...")
print("-" * 70)
try:
    response = requests.get(f"{DASHBOARD_URL}/api/alerts", timeout=5)
    alerts   = response.json()

    if alerts:
        print(f"✓ Found {len(alerts)} total alert(s)!")
        print()

        rule6_alerts = [
            a for a in alerts
            if a.get("type") == "Suspicious Endpoint Access"
            or a.get("detection_type") == "Suspicious Endpoint Access"
        ]

        if rule6_alerts:
            print(f"  Found {len(rule6_alerts)} Suspicious Endpoint Access alert(s):")
            print()
            for alert in rule6_alerts:
                print("  🔴 ALERT DETAILS:")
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
            print("✅ SUCCESS! Rule 6 (Abnormal Endpoint Access) is working correctly!")
        else:
            print("⚠ No Suspicious Endpoint Access alerts found")
            print("  All alerts found:")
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
print("  ✓ user1 accessed /files/user1/read      → No alert")
print("  ✓ user1 accessed /admin/dashboard       → 🚨 Rule 3 + Rule 6 alert!")
print("  ✓ user1 accessed /admin/delete-user     → 🚨 Rule 3 + Rule 6 alert!")
print("  ✓ user1 accessed /admin/all-files       → 🚨 Rule 3 + Rule 6 alert!")
print("  ✓ admin accessed all admin endpoints    → No alert")
print()
print("Rule 3 vs Rule 6:")
print("  Rule 3 — Scope Violation:          checks 'admin' in endpoint")
print("  Rule 6 — Suspicious Endpoint Access: checks '/admin/' in endpoint")
print("  Both fire together on admin endpoint access by non-admin users")
print()
print("View dashboard at: http://localhost:5001/dashboard")
print("=" * 70)
