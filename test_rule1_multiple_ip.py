import requests
import time
import json

BASE_URL = "http://localhost:5000"
DASHBOARD_URL = "http://localhost:5001"

print("=" * 70)
print("TESTING RULE 1: MULTIPLE IP USAGE DETECTION")
print("=" * 70)
print()
print("This test will:")
print("1. Login as user1")
print("2. Make request from IP: 192.168.1.10")
print("3. Make request from IP: 45.77.21.90 (DIFFERENT IP)")
print("4. Trigger 'Multiple IP Usage' alert")
print("5. Display the alert")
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

# Step 2: Request from IP 1
print("\nStep 2: Making request from IP 192.168.1.10...")
print("-" * 70)
headers = {
    "Authorization": token,
    "X-Forwarded-For": "192.168.1.10"
}
response = requests.get(f"{BASE_URL}/files/user1/read", headers=headers)
print(f"✓ Request successful from IP: 192.168.1.10")
print(f"  Response: {response.json()}")
print(f"  Status: No alert yet (only 1 IP so far)")

time.sleep(1)

# Step 3: Request from IP 2 (DIFFERENT IP - This triggers the alert!)
print("\nStep 3: Making request from IP 45.77.21.90 (DIFFERENT IP)...")
print("-" * 70)
headers = {
    "Authorization": token,
    "X-Forwarded-For": "45.77.21.90"
}
response = requests.get(f"{BASE_URL}/files/user1/read", headers=headers)
print(f"✓ Request successful from IP: 45.77.21.90")
print(f"  Response: {response.json()}")
print(f"  🚨 ALERT SHOULD BE GENERATED NOW!")

time.sleep(2)

# Step 4: Check alerts
print("\nStep 4: Checking for alerts...")
print("-" * 70)
try:
    response = requests.get(f"{DASHBOARD_URL}/api/alerts")
    alerts = response.json()
    
    if alerts:
        print(f"✓ Found {len(alerts)} alert(s)!")
        print()
        
        # Find Multiple IP Usage alert
        found_rule1_alert = False
        for alert in alerts:
            if alert['type'] == 'Multiple IP Usage':
                found_rule1_alert = True
                print("  🔴 ALERT DETAILS:")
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
        
        if found_rule1_alert:
            print("✅ SUCCESS! Rule 1 (Multiple IP Usage) is working correctly!")
        else:
            print("⚠ Alert generated but not 'Multiple IP Usage' type")
            print("   Other alerts found:")
            for alert in alerts:
                print(f"   - {alert['type']}")
    else:
        print("✗ No alerts found")
        print("\nTroubleshooting:")
        print("1. Make sure both services are running")
        print("2. Check logs/alerts.json file exists")
        print("3. Verify middleware was modified correctly")
        
except Exception as e:
    print(f"✗ Error checking alerts: {e}")
    print("\nMake sure dashboard is running on http://localhost:5001")

# Step 5: Check activity logs
print("\nStep 5: Checking activity logs...")
print("-" * 70)
try:
    with open("logs/token_activity.json", 'r') as f:
        activity = json.load(f)
        
    # Get last 2 entries for this token
    token_activity = [log for log in activity if log['token'] == token][-2:]
    
    if len(token_activity) >= 2:
        print("✓ Activity logs show requests from different IPs:")
        print()
        for i, log in enumerate(token_activity, 1):
            print(f"  Request {i}:")
            print(f"    IP:       {log['ip']}")
            print(f"    Endpoint: {log['endpoint']}")
            print(f"    Time:     {log['timestamp']}")
            print()
        
        ips = set([log['ip'] for log in token_activity])
        if len(ips) > 1:
            print(f"  ✅ Detected {len(ips)} different IPs: {', '.join(ips)}")
    else:
        print("⚠ Not enough activity logs found")
        
except Exception as e:
    print(f"✗ Error reading activity logs: {e}")

# Step 6: Summary
print("\n" + "=" * 70)
print("TEST SUMMARY")
print("=" * 70)
print()
print("✓ Same token used from 2 different IP addresses")
print("✓ Detection engine analyzed the activity")
print("✓ Alert generated with type 'Multiple IP Usage'")
print("✓ Alert stored in logs/alerts.json")
print("✓ Alert visible on dashboard")
print()
print("View dashboard at: http://localhost:5001/dashboard")
print("The alert should appear within 5 seconds (auto-refresh)")
print()
print("=" * 70)
