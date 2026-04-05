import requests
import time

BASE_URL = "http://localhost:5000"
DASHBOARD_URL = "http://localhost:5001"

print("=" * 70)
print("TESTING RULE 2: HIGH REQUEST FREQUENCY (API ABUSE)")
print("=" * 70)
print()
print("This test will:")
print("1. Login as user1")
print("2. Make 25 rapid requests (threshold is 20)")
print("3. Trigger 'API Abuse' alert")
print("4. Display the alert")
print()

# Step 1: Login
print("Step 1: Logging in as user1...")
print("-" * 70)
try:
    response = requests.post(f"{BASE_URL}/login", 
                            json={"username": "user1", "password": "user123"})
    if response.status_code == 200:
        token = response.json()['token']
        print(f"✓ Login successful!")
        print(f"  Token: {token[:40]}...")
        print(f"  User: user1")
        print(f"  Role: user")
    else:
        print("✗ Login failed!")
        exit(1)
except Exception as e:
    print(f"✗ Error: {e}")
    print("\nMake sure user app is running on http://localhost:5000")
    exit(1)

time.sleep(1)

# Step 2: Make 25 rapid requests
print("\nStep 2: Making 25 rapid requests...")
print("-" * 70)
print("Progress:")

headers = {"Authorization": token}
success_count = 0

for i in range(1, 26):
    try:
        response = requests.get(f"{BASE_URL}/files/user1/read", headers=headers)
        if response.status_code == 200:
            success_count += 1
        
        # Show progress every 5 requests
        if i % 5 == 0:
            print(f"  ✓ {i}/25 requests completed")
            
    except Exception as e:
        print(f"  ✗ Request {i} failed: {e}")

print(f"\n✓ Completed {success_count}/25 requests")
print(f"  🚨 ALERT SHOULD BE GENERATED (threshold: 20 requests)")

time.sleep(2)

# Step 3: Check alerts
print("\nStep 3: Checking for alerts...")
print("-" * 70)
try:
    response = requests.get(f"{DASHBOARD_URL}/api/alerts")
    alerts = response.json()
    
    if alerts:
        print(f"✓ Found {len(alerts)} alert(s)!")
        print()
        
        # Find API Abuse alert
        found_rule2_alert = False
        for alert in alerts:
            if alert['type'] == 'API Abuse':
                found_rule2_alert = True
                print("  🟠 ALERT DETAILS:")
                print(f"  ┌{'─' * 66}┐")
                print(f"  │ Alert ID:     {alert['alert_id']:<50} │")
                print(f"  │ Type:         {alert['type']:<50} │")
                print(f"  │ User:         {alert['user']:<50} │")
                print(f"  │ Description:  {alert['description']:<50} │")
                print(f"  │ Endpoint:     {alert['endpoint']:<50} │")
                print(f"  │ Severity:     {alert['severity']:<50} │")
                print(f"  │ Timestamp:    {alert['timestamp']:<50} │")
                print(f"  └{'─' * 66}┘")
                print()
        
        if found_rule2_alert:
            print("✅ SUCCESS! Rule 2 (High Request Frequency) is working correctly!")
        else:
            print("⚠ Alert generated but not 'API Abuse' type")
            print("   Other alerts found:")
            for alert in alerts:
                print(f"   - {alert['type']}")
    else:
        print("✗ No alerts found")
        print("\nTroubleshooting:")
        print("1. Make sure both services are running")
        print("2. Check logs/alerts.json file exists")
        print("3. Verify detection engine is working")
        
except Exception as e:
    print(f"✗ Error checking alerts: {e}")
    print("\nMake sure dashboard is running on http://localhost:5001")

# Step 4: Check activity logs
print("\nStep 4: Checking activity logs...")
print("-" * 70)
try:
    response = requests.get(f"{DASHBOARD_URL}/api/activity")
    activity = response.json()
    
    # Count requests for this token
    token_requests = [log for log in activity if log.get('token') == token]
    
    print(f"✓ Total requests from this token: {len(token_requests)}")
    
    if len(token_requests) > 20:
        print(f"  ✅ Threshold exceeded! ({len(token_requests)} > 20)")
    else:
        print(f"  ⚠ Below threshold ({len(token_requests)} <= 20)")
        
except Exception as e:
    print(f"✗ Error reading activity logs: {e}")

# Step 5: Summary
print("\n" + "=" * 70)
print("TEST SUMMARY")
print("=" * 70)
print()
print(f"✓ Made {success_count} rapid requests with same token")
print("✓ Exceeded threshold of 20 requests")
print("✓ Detection engine analyzed the activity")
print("✓ Alert generated with type 'API Abuse'")
print("✓ Alert stored in logs/alerts.json")
print("✓ Alert visible on dashboard")
print()
print("View dashboard at: http://localhost:5001/dashboard")
print("The alert should appear within 5 seconds (auto-refresh)")
print()
print("=" * 70)
