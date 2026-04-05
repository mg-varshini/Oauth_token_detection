import requests
import time

BASE_URL = "http://localhost:5000"
DASHBOARD_URL = "http://localhost:5001"

def print_section(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

def login(username, password):
    response = requests.post(f"{BASE_URL}/login", 
                            json={"username": username, "password": password})
    if response.status_code == 200:
        data = response.json()
        print(f"✓ Login successful for {username}")
        print(f"  Token: {data['token'][:20]}...")
        print(f"  Role: {data['role']}")
        print(f"  Scope: {', '.join(data['scope'])}")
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
    elif method == "PUT":
        response = requests.put(f"{BASE_URL}{endpoint}", headers=headers)
    elif method == "DELETE":
        response = requests.delete(f"{BASE_URL}{endpoint}", headers=headers)
    
    status = "✓" if response.status_code < 400 else "✗"
    print(f"{status} {method} {endpoint} - Status: {response.status_code}")
    return response

def test_normal_behavior():
    print_section("TEST 1: Normal User Behavior")
    
    token = login("user1", "user123")
    if token:
        make_request("/files/user1/read", token, "GET")
        make_request("/files/user1/write", token, "POST")
        print("\n✓ Normal behavior - No alerts expected")

def test_scope_violation():
    print_section("TEST 2: Scope Violation (User accessing admin endpoint)")
    
    token = login("user1", "user123")
    if token:
        make_request("/admin/delete-user", token, "DELETE")
        print("\n⚠ Alert expected: Scope Violation")

def test_unauthorized_file_access():
    print_section("TEST 3: Unauthorized File Access")
    
    token = login("user1", "user123")
    if token:
        make_request("/files/user2/read", token, "GET")
        print("\n⚠ Alert expected: Unauthorized Resource Access")

def test_high_frequency():
    print_section("TEST 4: High Request Frequency")
    
    token = login("user2", "user234")
    if token:
        print("Making 25 rapid requests...")
        for i in range(25):
            make_request("/files/user2/read", token, "GET")
            if i % 5 == 0:
                print(f"  Progress: {i+1}/25")
        print("\n⚠ Alert expected: API Abuse (High Request Frequency)")

def test_admin_access():
    print_section("TEST 5: Admin Access (Normal)")
    
    token = login("admin", "admin123")
    if token:
        make_request("/admin/dashboard", token, "GET")
        make_request("/admin/all-files", token, "GET")
        make_request("/files/user1/read", token, "GET")
        print("\n✓ Admin access - No alerts expected")

def check_dashboard():
    print_section("CHECKING SECURITY DASHBOARD")
    
    try:
        response = requests.get(f"{DASHBOARD_URL}/api/statistics")
        if response.status_code == 200:
            stats = response.json()
            print(f"Total Tokens: {stats['total_tokens']}")
            print(f"Total Requests: {stats['total_requests']}")
            print(f"Suspicious Alerts: {stats['suspicious_alerts']}")
            
            alerts_response = requests.get(f"{DASHBOARD_URL}/api/alerts")
            if alerts_response.status_code == 200:
                alerts = alerts_response.json()
                print(f"\nRecent Alerts:")
                for alert in alerts[-5:]:
                    atype = alert.get('detection_type') or alert.get('type')
            print(f"  [{alert['severity']}] {atype} - {alert['user']} - {alert['endpoint']} (token: {alert.get('token','')})")
        else:
            print("✗ Dashboard not accessible")
    except:
        print("✗ Dashboard not running on port 5001")

def main():
    print("\n" + "=" * 60)
    print("OAUTH TOKEN ABUSE DETECTION - TEST SUITE")
    print("=" * 60)
    print("\nThis script will test various scenarios to trigger alerts")
    print("Make sure both services are running:")
    print("  - User App: http://localhost:5000")
    print("  - Dashboard: http://localhost:5001")
    print("\nStarting tests in 3 seconds...")
    time.sleep(3)
    
    try:
        test_normal_behavior()
        time.sleep(1)
        
        test_scope_violation()
        time.sleep(1)
        
        test_unauthorized_file_access()
        time.sleep(1)
        
        test_high_frequency()
        time.sleep(1)
        
        test_admin_access()
        time.sleep(1)
        
        check_dashboard()
        
        print("\n" + "=" * 60)
        print("TESTS COMPLETED")
        print("=" * 60)
        print(f"\nView full dashboard at: {DASHBOARD_URL}/dashboard")
        
    except requests.exceptions.ConnectionError:
        print("\n✗ ERROR: Cannot connect to services")
        print("Please make sure both services are running:")
        print("  python web_app/app.py")
        print("  python dashboard/dashboard_app.py")

if __name__ == "__main__":
    main()
