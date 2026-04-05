import requests
import time

BASE_URL = "http://localhost:5000"
DASHBOARD_URL = "http://localhost:5001"

print("=" * 70)
print("TESTING RULE 3: SCOPE VIOLATION DETECTION")
print("=" * 70)
print()
print("This test will:")
print("1. Login as user1 (role: user, scope: read, write)")
print("2. Try to access /admin/dashboard  (admin only)")
print("3. Try to access /admin/delete-user (admin only)")
print("4. Try to access /admin/all-files   (admin only)")
print("5. Trigger 'Scope Violation' alert")
print("6. Display the alert")
print()

# ── Step 1: Login as user1 ────────────────────────────────────────────────────
print("Step 1: Logging in as user1...")
print("-" * 70)
try:
    response = requests.post(f"{BASE_URL}/login",
                             json={"username": "user1", "password": "user123"})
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
except Exception as e:
    print(f"✗ Error: {e}")
    print("\nMake sure user app is running on http://localhost:5000")
    exit(1)

time.sleep(1)

# ── Step 2: Normal request (no alert expected) ────────────────────────────────
print("\nStep 2: Making normal request (should NOT trigger alert)...")
print("-" * 70)
headers  = {"Authorization": token}
response = requests.get(f"{BASE_URL}/files/user1/read", headers=headers)
print(f"✓ GET /files/user1/read → Status: {response.status_code}")
print(f"  Response: {response.json()}")
print(f"  Status: No alert (normal access)")

time.sleep(1)

# ── Step 3: Try admin/dashboard ───────────────────────────────────────────────
print("\nStep 3: Trying to access /admin/dashboard (ADMIN ONLY)...")
print("-" * 70)
response = requests.get(f"{BASE_URL}/admin/dashboard", headers=headers)
print(f"✓ GET /admin/dashboard → Status: {response.status_code}")
print(f"  Response: {response.json()}")
print(f"  🚨 Scope Violation alert should be generated!")

time.sleep(1)

# ── Step 4: Try admin/delete-user ─────────────────────────────────────────────
print("\nStep 4: Trying to access /admin/delete-user (ADMIN ONLY)...")
print("-" * 70)
response = requests.delete(f"{BASE_URL}/admin/delete-user", headers=headers)
print(f"✓ DELETE /admin/delete-user → Status: {response.status_code}")
print(f"  Response: {response.json()}")
print(f"  🚨 Another Scope Violation alert should be generated!")

time.sleep(1)

# ── Step 5: Try admin/all-files ───────────────────────────────────────────────
print("\nStep 5: Trying to access /admin/all-files (ADMIN ONLY)...")
print("-" * 70)
response = requests.get(f"{BASE_URL}/admin/all-files", headers=headers)
print(f"✓ GET /admin/all-files → Status: {response.status_code}")
print(f"  Response: {response.json()}")
print(f"  🚨 Another Scope Violation alert should be generated!")

time.sleep(2)

# ── Step 6: Verify admin CAN access (no alert) ───────────────────────────────
print("\nStep 6: Verifying admin access works normally (NO alert expected)...")
print("-" * 70)
try:
    admin_response = requests.post(f"{BASE_URL}/login",
                                   json={"username": "admin", "password": "admin123"})
    admin_token = admin_response.json()["token"]
    admin_headers = {"Authorization": admin_token}

    response = requests.get(f"{BASE_URL}/admin/dashboard", headers=admin_headers)
    print(f"✓ Admin GET /admin/dashboard → Status: {response.status_code}")
    print(f"  Response: {response.json()}")
    print(f"  ✅ No alert (admin has permission)")
except Exception as e:
    print(f"✗ Error: {e}")

time.sleep(2)

# ── Step 7: Check alerts ──────────────────────────────────────────────────────
print("\nStep 7: Checking for alerts...")
print("-" * 70)
try:
    response = requests.get(f"{DASHBOARD_URL}/api/alerts")
    data = response.json()
    alerts = data if isinstance(data, list) else data.get("alerts", [])

    if alerts:
        print(f"✓ Found {len(alerts)} alert(s) total!")
        print()

        scope_alerts = [a for a in alerts if a.get("type") == "Scope Violation"
                        or a.get("detection_type") == "Scope Violation"]

        if scope_alerts:
            print(f"  Found {len(scope_alerts)} Scope Violation alert(s):")
            print()
            for alert in scope_alerts:
                print("  🔴 ALERT DETAILS:")
                print(f"  ┌{'─' * 66}┐")
                print(f"  │ Alert ID:     {alert['alert_id']:<50} │")
                print(f"  │ Type:         {alert.get('type', alert.get('detection_type', 'N/A')):<50} │")
                print(f"  │ User:         {alert['user']:<50} │")
                print(f"  │ Description:  {alert['description']:<50} │")
                print(f"  │ Endpoint:     {alert['endpoint']:<50} │")
                print(f"  │ Severity:     {alert['severity']:<50} │")
                print(f"  │ Timestamp:    {alert['timestamp']:<50} │")
                print(f"  └{'─' * 66}┘")
                print()
            print("✅ SUCCESS! Rule 3 (Scope Violation) is working correctly!")
        else:
            print("⚠ No Scope Violation alerts found")
            print("  Other alerts found:")
            for alert in alerts:
                print(f"  - {alert.get('type', alert.get('detection_type'))}")
    else:
        print("✗ No alerts found")
        print("\nTroubleshooting:")
        print("1. Make sure both services are running")
        print("2. Check logs/alerts.json file exists")
        print("3. Verify detection engine is working")

except Exception as e:
    print(f"✗ Error checking alerts: {e}")
    print("\nMake sure dashboard is running on http://localhost:5001")

# ── Step 8: Summary ───────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("TEST SUMMARY")
print("=" * 70)
print()
print("What was tested:")
print("  ✓ user1 (role: user) tried to access 3 admin endpoints")
print("  ✓ /admin/dashboard    → Scope Violation alert")
print("  ✓ /admin/delete-user  → Scope Violation alert")
print("  ✓ /admin/all-files    → Scope Violation alert")
print("  ✓ admin access verified (no alert for admin)")
print()
print("Detection Logic:")
print('  if "admin" in endpoint AND role != "admin"')
print("       → Generate Scope Violation alert (High severity)")
print()
print("View dashboard at: http://localhost:5001/dashboard")
print("Alerts appear within 5 seconds (auto-refresh)")
print()
print("=" * 70)
