# Rule 6: Abnormal Endpoint Access Detection

## 📋 Overview

**Rule 6** detects when a non-admin user attempts to access high-privilege
`/admin/` endpoints. It specifically flags **privilege escalation attempts**
— where a regular user tries to reach endpoints they should never be
touching, regardless of whether they succeed or fail.

---

## 🎯 Detection Criteria

| Property | Value |
|----------|-------|
| **Rule Name** | Abnormal Endpoint Access |
| **Alert Type** | Suspicious Endpoint Access |
| **Trigger Condition** | Non-admin user accesses any `/admin/` endpoint |
| **Severity Level** | 🔴 High |
| **Detection Method** | Endpoint path check + role check |

---

## 🔍 Rule 6 vs Rule 3 — What's the Difference?

Both rules fire on the same action, but they represent **two different threat perspectives**:

| | Rule 3 | Rule 6 |
|---|---|---|
| **Alert Type** | Scope Violation | Suspicious Endpoint Access |
| **Focus** | Permission boundary crossed | Privilege escalation pattern |
| **Trigger** | `"admin" in endpoint` | `"/admin/" in endpoint` |
| **Severity** | 🔴 High | 🔴 High |
| **Real-world analogy** | "You don't have permission" | "You shouldn't even know this exists" |

### Why have both?

- **Rule 3** catches the permission violation — the user went outside their scope
- **Rule 6** catches the escalation intent — the user is probing admin infrastructure
- Together they give security analysts **two separate alert signals** for the same event, which is standard in real SIEM systems (e.g. Splunk, AWS Security Hub)

---

## 💡 How It Works

### **Detection Code (from `detection_engine.py`):**

```python
# Rule 6: Abnormal Endpoint Access
if "/admin/" in endpoint and log_entry["role"] != "admin":
    generate_alert(
        token, user,
        "Suspicious Endpoint Access",
        "Unusual high-privilege endpoint access attempt",
        endpoint,
        "High"
    )
```

### **Logic in Simple Words:**

```
IF endpoint contains "/admin/"
AND user role is NOT "admin"
THEN → Generate Suspicious Endpoint Access Alert!
```

### **Detection Flow:**

```
User makes request to any endpoint
            ↓
Does endpoint contain "/admin/"?
            ↓
    YES ────────────────────────────────┐
            ↓                           │
    NO → No Rule 6 alert                ↓
                            Is user role "admin"?
                                        ↓
                            YES → ✅ Allow, no alert
                                        ↓
                            NO  → 🚨 Generate Alert!
                                  (fires alongside Rule 3)
```

---

## 📊 Scenarios

### Scenario 1: user1 tries /admin/dashboard ❌
```
User:     user1
Role:     user
Endpoint: GET /admin/dashboard

Rule 6 check: "/admin/" in "/admin/dashboard" → TRUE
Role check:   role != "admin" → TRUE

Result: 🚨 ALERT - Suspicious Endpoint Access (High)
        🚨 ALERT - Scope Violation (High)  ← Rule 3 also fires
```

### Scenario 2: user1 tries /admin/delete-user ❌
```
User:     user1
Role:     user
Endpoint: DELETE /admin/delete-user

Rule 6 check: "/admin/" in "/admin/delete-user" → TRUE
Role check:   role != "admin" → TRUE

Result: 🚨 ALERT - Suspicious Endpoint Access (High)
```

### Scenario 3: admin accesses /admin/dashboard ✅
```
User:     admin
Role:     admin
Endpoint: GET /admin/dashboard

Rule 6 check: "/admin/" in "/admin/dashboard" → TRUE
Role check:   role != "admin" → FALSE (role IS "admin")

Result: ✅ NO ALERT - Legitimate admin access
```

### Scenario 4: user1 accesses own files ✅
```
User:     user1
Role:     user
Endpoint: GET /files/user1/read

Rule 6 check: "/admin/" in "/files/user1/read" → FALSE

Result: ✅ NO ALERT - Normal file access
```

---

## 📝 Alert Object Generated

```json
{
  "alert_id": "ALERT002",
  "token": "abc123-def456-ghi789",
  "user": "user1",
  "type": "Suspicious Endpoint Access",
  "description": "Unusual high-privilege endpoint access attempt",
  "endpoint": "/admin/delete-user",
  "timestamp": "2024-01-15 14:30:45",
  "severity": "High"
}
```

---

## 🧪 Testing Methods

### Method 1: Automated Test Script (Recommended)

```bash
python test_rule6_abnormal_endpoint.py
```

**Expected Output:**
```
======================================================================
TESTING RULE 6: ABNORMAL ENDPOINT ACCESS DETECTION
======================================================================

Step 1: Logging in as user1...
✓ Login successful!
  User:  user1
  Role:  user

Step 2: Normal requests (should NOT trigger any alert)...
✓ GET  /files/user1/read  → Status: 200
✓ POST /files/user1/write → Status: 200
  ✅ No alert (normal user file access)

Step 3: Accessing /admin/dashboard (ALERT expected!)...
✓ GET /admin/dashboard → Status: 403
  🚨 Rule 3 (Scope Violation) + Rule 6 (Suspicious Endpoint) fired!

Step 4: Accessing /admin/delete-user (ALERT expected!)...
✓ DELETE /admin/delete-user → Status: 403
  🚨 Rule 3 + Rule 6 fired!

Step 5: Accessing /admin/all-files (ALERT expected!)...
✓ GET /admin/all-files → Status: 403
  🚨 Rule 3 + Rule 6 fired!

Step 6: Admin accessing admin endpoints (NO alert expected)...
✓ Admin GET /admin/dashboard  → Status: 200
✓ Admin GET /admin/all-files  → Status: 200
  ✅ No Rule 6 alert (admin role is authorized)

Step 7: Checking for Rule 6 alerts...
✓ Found 6 total alert(s)!
  Found 3 Suspicious Endpoint Access alert(s):

  🔴 ALERT DETAILS:
  ┌──────────────────────────────────────────────────────────────────┐
  │ Alert ID:     ALERT002                                           │
  │ Type:         Suspicious Endpoint Access                         │
  │ User:         user1                                              │
  │ Description:  Unusual high-privilege endpoint access attempt     │
  │ Endpoint:     /admin/dashboard                                   │
  │ Severity:     High                                               │
  │ Timestamp:    2024-01-15 14:30:45                                │
  └──────────────────────────────────────────────────────────────────┘

✅ SUCCESS! Rule 6 (Abnormal Endpoint Access) is working correctly!
```

---

### Method 2: Manual Testing with curl

#### Step 1: Login as user1
```bash
curl -X POST http://localhost:5000/login ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"user1\",\"password\":\"user123\"}"
```
**Copy the token!**

#### Step 2: Hit admin endpoints
```bash
# Test 1
curl -X GET http://localhost:5000/admin/dashboard ^
  -H "Authorization: YOUR_TOKEN_HERE"

# Test 2
curl -X DELETE http://localhost:5000/admin/delete-user ^
  -H "Authorization: YOUR_TOKEN_HERE"

# Test 3
curl -X GET http://localhost:5000/admin/all-files ^
  -H "Authorization: YOUR_TOKEN_HERE"
```

#### Step 3: Check alerts
```bash
curl http://localhost:5001/api/alerts
type logs\alerts.json
```

---

### Method 3: PowerShell Script

```powershell
# Login as user1
$body = '{"username":"user1","password":"user123"}'
$response = Invoke-RestMethod -Uri "http://localhost:5000/login" `
    -Method Post -Body $body -ContentType "application/json"
$token = $response.token
$headers = @{Authorization = $token}

# Hit admin endpoints
"GET /admin/dashboard", "DELETE /admin/delete-user", "GET /admin/all-files" | ForEach-Object {
    Write-Host "Trying: $_"
}

Invoke-RestMethod -Uri "http://localhost:5000/admin/dashboard" `
    -Headers $headers -ErrorAction SilentlyContinue
Invoke-RestMethod -Uri "http://localhost:5000/admin/delete-user" `
    -Method Delete -Headers $headers -ErrorAction SilentlyContinue
Invoke-RestMethod -Uri "http://localhost:5000/admin/all-files" `
    -Headers $headers -ErrorAction SilentlyContinue

# Check alerts
Start-Sleep 1
$alerts = Invoke-RestMethod -Uri "http://localhost:5001/api/alerts"
$alerts | Where-Object {$_.type -eq "Suspicious Endpoint Access"} | Format-Table
```

---

## 📈 Dashboard Display After Rule 6 Triggers

### Recent Alerts Panel:
```
┌──────────────────────────────────────────────────────────────────────────┐
│ Severity │ Type                      │ User  │ Endpoint           │ Time │
├──────────┼───────────────────────────┼───────┼────────────────────┼──────┤
│ 🔴 High  │ Suspicious Endpoint Access│ user1 │ /admin/all-files   │14:30 │
│ 🔴 High  │ Scope Violation           │ user1 │ /admin/all-files   │14:30 │
│ 🔴 High  │ Suspicious Endpoint Access│ user1 │ /admin/delete-user │14:29 │
│ 🔴 High  │ Scope Violation           │ user1 │ /admin/delete-user │14:29 │
│ 🔴 High  │ Suspicious Endpoint Access│ user1 │ /admin/dashboard   │14:28 │
│ 🔴 High  │ Scope Violation           │ user1 │ /admin/dashboard   │14:28 │
└──────────────────────────────────────────────────────────────────────────┘
```
Rule 3 and Rule 6 always appear in **pairs** for the same endpoint access.

---

## 🌍 Real-World Comparison

### This System:
```
user1 → GET /admin/dashboard
→ Rule 6: "Suspicious Endpoint Access" (High)
→ Rule 3: "Scope Violation" (High)
→ Both alerts sent to dashboard
```

### Real-World SIEM (e.g. Splunk / AWS Security Hub):
```
IAM user without admin policy → calls iam:CreateUser
→ Alert: "Unauthorized API Call" (CloudTrail)
→ Alert: "Privilege Escalation Attempt" (Security Hub)
→ Two separate findings for the same event
```

### Real-World Attacks This Detects:
```
1. Privilege Escalation
   Regular user trying to gain admin capabilities

2. API Reconnaissance
   Attacker probing which admin endpoints exist

3. Compromised Account
   Stolen regular-user token used to explore admin surface

4. Insider Threat
   Employee attempting unauthorized admin operations
```

---

## ⚙️ Configuration

### Current Detection:
```python
if "/admin/" in endpoint and log_entry["role"] != "admin":
```

### Extend to custom high-privilege paths:
```python
HIGH_PRIVILEGE_PATHS = ["/admin/", "/superuser/", "/internal/", "/system/"]
if any(path in endpoint for path in HIGH_PRIVILEGE_PATHS):
    if log_entry["role"] != "admin":
        generate_alert(token, user, "Suspicious Endpoint Access",
                       f"Unauthorized access to high-privilege endpoint",
                       endpoint, "High")
```

---

## 🔧 Troubleshooting

### Problem: No Rule 6 alert, but Rule 3 fires
- Rule 3 checks `"admin" in endpoint` (broader)
- Rule 6 checks `"/admin/" in endpoint` (stricter — needs the slash)
- If your endpoint is `/adminpanel` → Rule 3 fires, Rule 6 does not

### Problem: No alerts at all
1. Confirm you are logged in as `user1` or `user2`, NOT `admin`
2. Confirm endpoint contains `/admin/` with slashes
3. Check `logs/alerts.json` directly

### Problem: Alert not showing on dashboard
1. Wait 5 seconds (auto-refresh)
2. Hard refresh browser (Ctrl + F5)
3. Check `logs/alerts.json` directly

---

## ✅ Success Checklist

- [ ] Logged in as user1 (not admin)
- [ ] Accessed at least one `/admin/` endpoint
- [ ] Got 403 response from server
- [ ] Alert type is "Suspicious Endpoint Access"
- [ ] Alert severity is "High"
- [ ] Rule 3 "Scope Violation" also fired (pair alert)
- [ ] Admin access produced no Rule 6 alert

---

## 🔗 Related Rules

| Rule | Relationship |
|------|-------------|
| Rule 3 | Always fires together with Rule 6 on admin endpoint access |
| Rule 1 | Attacker using stolen token from different IP may also hit admin endpoints |
| Rule 4 | Similar unauthorized access pattern but for file resources |

---

## 📋 Summary

| Property    | Details                                           |
|-------------|---------------------------------------------------|
| Rule Number | Rule 6                                            |
| Rule Name   | Abnormal Endpoint Access                          |
| Trigger     | Non-admin user accesses any `/admin/` endpoint    |
| Severity    | 🔴 High                                           |
| Alert Type  | Suspicious Endpoint Access                        |
| Test Script | `test_rule6_abnormal_endpoint.py`                 |
| Fires With  | Rule 3 (always fires together)                    |
| Real-World  | Privilege escalation, API reconnaissance          |

---

**Rule 6 catches attackers probing your admin infrastructure!** 🔴🛡️
