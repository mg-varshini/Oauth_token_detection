# Rule 3: Scope Violation Detection

## 📋 Overview

**Rule 3** detects when a user tries to access an endpoint that their
token does **NOT have permission** to access. This is called a
**Scope Violation** — the user is going outside the boundaries of
their assigned role.

---

## 🎯 Detection Criteria

| Property         | Value                                          |
|------------------|------------------------------------------------|
| Rule Name        | Scope Violation                                |
| Alert Type       | Scope Violation                                |
| Trigger          | Non-admin user accesses any `/admin/` endpoint |
| Severity         | 🔴 High                                        |
| Detection Method | Check endpoint + check user role               |

---

## 👥 Role and Scope Table

| User  | Password | Role  | Allowed Scope              |
|-------|----------|-------|----------------------------|
| admin | admin123 | admin | read, write, delete, admin |
| user1 | user123  | user  | read, write                |
| user2 | user234  | user  | read, write                |

### What Each Role Can Access:

```
user (user1, user2)
├── GET  /files/user1/read      ✅ Allowed
├── POST /files/user1/write     ✅ Allowed
├── PUT  /files/user1/modify    ✅ Allowed
├── GET  /admin/dashboard       ❌ BLOCKED → Alert!
├── DELETE /admin/delete-user   ❌ BLOCKED → Alert!
└── GET  /admin/all-files       ❌ BLOCKED → Alert!

admin
├── GET  /files/user1/read      ✅ Allowed
├── GET  /admin/dashboard       ✅ Allowed
├── DELETE /admin/delete-user   ✅ Allowed
└── GET  /admin/all-files       ✅ Allowed
```

---

## 💡 How Detection Works

### Detection Code (from `detection_engine.py`):

```python
# Rule 3: Scope Violation
if "admin" in endpoint and log_entry["role"] != "admin":
    generate_alert(
        token, user,
        "Scope Violation",
        "User attempted admin endpoint without permission",
        endpoint,
        "High"
    )
```

### Logic in Simple Words:

```
IF endpoint contains "admin"
AND user role is NOT "admin"
THEN → Generate Scope Violation Alert!
```

### Detection Flow:

```
User makes request
        ↓
Extract endpoint from request
        ↓
Does endpoint contain "admin"?
        ↓
   YES  ──────────────────────────────────┐
        ↓                                 │
   NO → No violation, continue            │
                                          ↓
                              Is user DAshboARD should be look like real dashboard
it should contains recent alert, history of alert should have if we redirect on history alert, and normal token activity should be list out in that dashboard
that dashboard should be look like professional whth attractive uirole "admin"?
                                          ↓
                              YES → ✅ Allow, no alert
                                          ↓
                              NO  → 🚨 Generate Alert!
```

---

## 📊 Scenarios

### Scenario 1: user1 tries admin dashboard ❌
```
User:     user1
Role:     user
Endpoint: GET /admin/dashboard

Check: "admin" in "/admin/dashboard" → TRUE
Check: role != "admin" → TRUE (role is "user")

Result: 🚨 ALERT - Scope Violation (High)
```

### Scenario 2: user1 tries to delete user ❌
```
User:     user1
Role:     user
Endpoint: DELETE /admin/delete-user

Check: "admin" in "/admin/delete-user" → TRUE
Check: role != "admin" → TRUE

Result: 🚨 ALERT - Scope Violation (High)
```

### Scenario 3: admin accesses admin endpoint ✅
```
User:     admin
Role:     admin
Endpoint: GET /admin/dashboard

Check: "admin" in "/admin/dashboard" → TRUE
Check: role != "admin" → FALSE (role IS "admin")

Result: ✅ NO ALERT - Legitimate access
```

### Scenario 4: user1 accesses own files ✅
```
User:     user1
Role:     user
Endpoint: GET /files/user1/read

Check: "admin" in "/files/user1/read" → FALSE

Result: ✅ NO ALERT - Normal access
```

---

## 📝 Alert Object Generated

```json
{
  "alert_id": "ALERT001",
  "token": "abc123-def456-ghi789",
  "user": "user1",
  "type": "Scope Violation",
  "description": "User attempted admin endpoint without permission",
  "endpoint": "/admin/delete-user",
  "timestamp": "2024-01-15 14:30:45",
  "severity": "High"
}
```

---

## 🧪 Testing Methods

### Method 1: Automated Test Script (Recommended)

```bash
python test_rule3_scope_violation.py
```

**Expected Output:**
```
======================================================================
TESTING RULE 3: SCOPE VIOLATION DETECTION
======================================================================

Step 1: Logging in as user1...
✓ Login successful!
  User:  user1
  Role:  user
  Scope: ['read', 'write']

Step 2: Making normal request (should NOT trigger alert)...
✓ GET /files/user1/read → Status: 200
  Status: No alert (normal access)

Step 3: Trying to access /admin/dashboard (ADMIN ONLY)...
✓ GET /admin/dashboard → Status: 403
  🚨 Scope Violation alert should be generated!

Step 4: Trying to access /admin/delete-user (ADMIN ONLY)...
✓ DELETE /admin/delete-user → Status: 403
  🚨 Another Scope Violation alert should be generated!

Step 5: Trying to access /admin/all-files (ADMIN ONLY)...
✓ GET /admin/all-files → Status: 403
  🚨 Another Scope Violation alert should be generated!

Step 6: Verifying admin access works normally (NO alert expected)...
✓ Admin GET /admin/dashboard → Status: 200
  ✅ No alert (admin has permission)

Step 7: Checking for alerts...
✓ Found 3 Scope Violation alert(s)!

  🔴 ALERT DETAILS:
  ┌──────────────────────────────────────────────────────────────────┐
  │ Alert ID:     ALERT001                                           │
  │ Type:         Scope Violation                                    │
  │ User:         user1                                              │
  │ Description:  User attempted admin endpoint without permission   │
  │ Endpoint:     /admin/dashboard                                   │
  │ Severity:     High                                               │
  │ Timestamp:    2024-01-15 14:30:45                                │
  └──────────────────────────────────────────────────────────────────┘

✅ SUCCESS! Rule 3 (Scope Violation) is working correctly!
```

---

### Method 2: Manual Testing with curl

#### Step 1: Login as user1
```bash
curl -X POST http://localhost:5000/login ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"user1\",\"password\":\"user123\"}"
```

**Copy the token from response!**

#### Step 2: Try Admin Endpoints

**Test 1 - Admin Dashboard:**
```bash
curl -X GET http://localhost:5000/admin/dashboard ^
  -H "Authorization: YOUR_TOKEN_HERE"
```

**Test 2 - Delete User:**
```bash
curl -X DELETE http://localhost:5000/admin/delete-user ^
  -H "Authorization: YOUR_TOKEN_HERE"
```

**Test 3 - All Files:**
```bash
curl -X GET http://localhost:5000/admin/all-files ^
  -H "Authorization: YOUR_TOKEN_HERE"
```

#### Step 3: Check Alerts
```bash
# Check alerts file
type logs\alerts.json

# Check via API
curl http://localhost:5001/api/alerts

# View dashboard
start http://localhost:5001/dashboard
```

---

### Method 3: PowerShell Script

```powershell
# Login as user1
$body = '{"username":"user1","password":"user123"}'
$response = Invoke-RestMethod -Uri "http://localhost:5000/login" `
    -Method Post -Body $body -ContentType "application/json"
$token = $response.token
Write-Host "Token: $($token.Substring(0,30))..."

# Try admin endpoints
$headers = @{Authorization = $token}

Write-Host "`nTrying /admin/dashboard..."
Invoke-RestMethod -Uri "http://localhost:5000/admin/dashboard" `
    -Headers $headers -ErrorAction SilentlyContinue

Write-Host "Trying /admin/delete-user..."
Invoke-RestMethod -Uri "http://localhost:5000/admin/delete-user" `
    -Method Delete -Headers $headers -ErrorAction SilentlyContinue

# Check alerts
Write-Host "`nChecking alerts..."
$alerts = Invoke-RestMethod -Uri "http://localhost:5001/api/alerts"
$alerts | Where-Object {$_.type -eq "Scope Violation"} | Format-Table
```

---

## 📈 Dashboard Display After Rule 3 Triggers

### System Statistics:
```
┌─────────────────────────────────────┐
│ Total Tokens:    2                  │
│ Total Requests:  4                  │
│ Suspicious Alerts: 3                │ ← 3 alerts generated
│ Active Tokens:   2                  │
└─────────────────────────────────────┘
```

### Recent Alerts Table:
```
┌──────────────────────────────────────────────────────────────────────┐
│ Alert ID │ User  │ Type            │ Endpoint          │ Severity    │
├──────────┼───────┼─────────────────┼───────────────────┼─────────────┤
│ ALERT003 │ user1 │ Scope Violation │ /admin/all-files  │ 🔴 High    │
│ ALERT002 │ user1 │ Scope Violation │ /admin/delete-user│ 🔴 High    │
│ ALERT001 │ user1 │ Scope Violation │ /admin/dashboard  │ 🔴 High    │
└──────────────────────────────────────────────────────────────────────┘
```

---

## 🌍 Real-World Comparison

### This System:
```
user1 token → tries DELETE /admin/delete-user
→ Rule 3 triggers
→ Alert: "Scope Violation" (High)
```

### Real-World OAuth (e.g., GitHub API):
```
Token scope: repo:read
Attempt: DELETE /repos/user/repo
→ 403 Forbidden
→ Security alert logged
→ Team notified
```

### Real-World Attacks This Detects:
```
1. Privilege Escalation
   Regular user trying to gain admin access

2. Compromised Account
   Attacker using stolen credentials
   trying to access admin functions

3. Insider Threat
   Employee trying unauthorized access

4. API Reconnaissance
   Attacker exploring admin endpoints
```

---

## ⚙️ Configuration

### Current Detection:
```python
# Triggers when endpoint contains "admin"
if "admin" in endpoint and log_entry["role"] != "admin":
```

### Customizing Detection:

**Add more restricted paths:**
```python
restricted_paths = ["/admin/", "/superuser/", "/root/"]
if any(path in endpoint for path in restricted_paths):
    if log_entry["role"] != "admin":
        generate_alert(...)
```

**Check specific scope:**
```python
required_scope = "admin"
if "admin" in endpoint and required_scope not in log_entry["scope"]:
    generate_alert(...)
```

---

## 🔧 Troubleshooting

### Problem: No alert generated

**Check 1:** Are you using user1 token (NOT admin)?
```bash
# Must login as user1, not admin
curl -X POST http://localhost:5000/login ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"user1\",\"password\":\"user123\"}"
```

**Check 2:** Is endpoint correct?
```bash
# Must contain "admin" in path
curl -X GET http://localhost:5000/admin/dashboard ^
  -H "Authorization: YOUR_TOKEN"
```

**Check 3:** Check detection engine file
```bash
type web_app\detection_engine.py | findstr "Scope"
```

### Problem: Getting 401 Unauthorized

**Cause:** Token is invalid or expired

**Solution:** Login again to get fresh token

### Problem: Alert not showing on dashboard

**Solution:**
1. Wait 5 seconds (auto-refresh)
2. Check `logs/alerts.json` directly
3. Hard refresh browser (Ctrl + F5)

---

## ✅ Success Checklist

After testing, verify:

- [ ] Logged in as user1 (not admin)
- [ ] Tried at least one `/admin/` endpoint
- [ ] Got 403 response from server
- [ ] Alert in `logs/alerts.json`
- [ ] Alert type is "Scope Violation"
- [ ] Alert severity is "High"
- [ ] Dashboard shows red alert
- [ ] Admin access still works normally (no alert)

---

## 🔗 Related Rules

| Rule | Relationship |
|------|-------------|
| Rule 6 | Also detects admin endpoint access (overlaps with Rule 3) |
| Rule 1 | Token theft often leads to scope violations |
| Rule 4 | Similar concept — accessing unauthorized resources |

---

## 📋 Summary

| Property    | Details                                        |
|-------------|------------------------------------------------|
| Rule Number | Rule 3                                         |
| Rule Name   | Scope Violation                                |
| Trigger     | Non-admin user accesses `/admin/` endpoint     |
| Severity    | 🔴 High                                        |
| Alert Type  | Scope Violation                                |
| Test Script | `test_rule3_scope_violation.py`                |
| Real-World  | Privilege escalation, compromised accounts     |

---

## 🚀 Quick Test Commands

```bash
# Automated (easiest)
python test_rule3_scope_violation.py

# Manual
curl -X POST http://localhost:5000/login ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"user1\",\"password\":\"user123\"}"

# Copy token then:
curl -X DELETE http://localhost:5000/admin/delete-user ^
  -H "Authorization: YOUR_TOKEN"

# Check results
type logs\alerts.json
start http://localhost:5001/dashboard
```

---

**Rule 3 detects one of the most dangerous attacks — privilege escalation!** 🔴🛡️
