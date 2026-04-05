# Rule 4: Unauthorized File Access Detection

## 📋 Overview

**Rule 4** detects when a user tries to access **another user's files**.
Every user can only access their own files. If user1 tries to read
user2's files, that is a security violation and an alert is generated.

---

## 🎯 Detection Criteria

| Property         | Value                                        |
|------------------|----------------------------------------------|
| Rule Name        | Unauthorized File Access                     |
| Alert Type       | Unauthorized Resource Access                 |
| Trigger          | User accesses another user's file endpoint   |
| Severity         | 🔴 High                                      |
| Detection Method | Compare file path username vs logged-in user |

---

## 👥 File Access Rules

```
user1 token
├── /files/user1/read    ✅ Allowed (own files)
├── /files/user1/write   ✅ Allowed (own files)
├── /files/user1/modify  ✅ Allowed (own files)
├── /files/user2/read    ❌ BLOCKED → Alert!
├── /files/user2/write   ❌ BLOCKED → Alert!
└── /files/user2/modify  ❌ BLOCKED → Alert!

user2 token
├── /files/user2/read    ✅ Allowed (own files)
├── /files/user2/write   ✅ Allowed (own files)
├── /files/user1/read    ❌ BLOCKED → Alert!
└── /files/user1/write   ❌ BLOCKED → Alert!

admin token
├── /files/user1/read    ✅ Allowed (admin can access all)
├── /files/user2/read    ✅ Allowed (admin can access all)
└── /files/admin/read    ✅ Allowed (admin can access all)
```

---

## 💡 How Detection Works

### Detection Code (from `detection_engine.py`):

```python
# Rule 4: Unauthorized File Access
if "/files/" in endpoint:
    path_parts   = endpoint.split("/")
    # endpoint = "/files/user2/read"
    # split  → ["", "files", "user2", "read"]
    #                          ↑
    #                     index [2] = accessed user

    if len(path_parts) > 2:
        accessed_user = path_parts[2]        # "user2"

        if accessed_user != user and log_entry["role"] != "admin":
            generate_alert(
                token, user,
                "Unauthorized Resource Access",
                f"User attempted to access {accessed_user}'s files",
                endpoint,
                "High"
            )
```

### Logic in Simple Words:

```
IF endpoint contains "/files/"
AND the username in the path != logged-in user
AND role is NOT admin
THEN → Generate Unauthorized Resource Access Alert!
```

### How Path is Parsed:

```
Endpoint:  /files/user2/read
           ↓
Split by "/":
["", "files", "user2", "read"]
  0     1       2        3
                ↑
           accessed_user = "user2"

Logged-in user = "user1"

user2 != user1 → ALERT!
```

---

## 📊 Scenarios

### Scenario 1: user1 reads own files ✅
```
Logged-in user: user1
Endpoint:       /files/user1/read
Accessed user:  user1

Check: user1 != user1 → FALSE
Result: ✅ NO ALERT - Own files
```

### Scenario 2: user1 reads user2's files ❌
```
Logged-in user: user1
Endpoint:       /files/user2/read
Accessed user:  user2

Check: user2 != user1 → TRUE
Check: role != admin  → TRUE
Result: 🚨 ALERT - Unauthorized Resource Access (High)
```

### Scenario 3: admin reads user2's files ✅
```
Logged-in user: admin
Endpoint:       /files/user2/read
Accessed user:  user2

Check: user2 != admin → TRUE
Check: role != admin  → FALSE (role IS admin)
Result: ✅ NO ALERT - Admin can access all files
```

### Scenario 4: user2 writes to user1's files ❌
```
Logged-in user: user2
Endpoint:       /files/user1/write
Accessed user:  user1

Check: user1 != user2 → TRUE
Check: role != admin  → TRUE
Result: 🚨 ALERT - Unauthorized Resource Access (High)
```

---

## 📝 Alert Object Generated

```json
{
  "alert_id": "ALERT001",
  "token": "abc123-def456-ghi789",
  "user": "user1",
  "type": "Unauthorized Resource Access",
  "description": "User attempted to access user2's files",
  "endpoint": "/files/user2/read",
  "timestamp": "2024-01-15 14:30:45",
  "severity": "High"
}
```

---

## 🧪 Testing Methods

### Method 1: Automated Test Script

```bash
python test_rule4_unauthorized_access.py
```

**Expected Output:**
```
======================================================================
TESTING RULE 4: UNAUTHORIZED FILE ACCESS DETECTION
======================================================================

Step 1: Logging in as user1...
✓ Login successful!
  User:  user1
  Role:  user
  Scope: ['read', 'write']

Step 2: user1 accessing OWN files (no alert)...
✓ GET /files/user1/read  → Status: 200
  ✅ No alert (user1 accessing own files)

Step 3: user1 accessing USER2's files (ALERT!)...
✓ GET /files/user2/read  → Status: 403
  🚨 ALERT should be generated!

Step 6: Checking for alerts...
✓ Found 3 Unauthorized File Access alert(s)!

  🔴 ALERT DETAILS:
  ┌──────────────────────────────────────────────────────────────────┐
  │ Alert ID:     ALERT001                                           │
  │ Type:         Unauthorized Resource Access                       │
  │ User:         user1                                              │
  │ Description:  User attempted to access user2's files            │
  │ Endpoint:     /files/user2/read                                  │
  │ Severity:     High                                               │
  └──────────────────────────────────────────────────────────────────┘

✅ SUCCESS! Rule 4 (Unauthorized File Access) is working!
```

---

### Method 2: Manual Testing via Browser Console

**Step 1:** Login at http://localhost:5000 as user1

**Step 2:** Open browser console (F12 → Console)

**Step 3:** Paste these commands one by one:

**Own files (No alert):**
```javascript
fetch('http://localhost:5000/files/user1/read', {
    headers: { 'Authorization': 'YOUR_TOKEN_HERE' }
})
.then(r => r.json())
.then(data => console.log('Own files:', data));
```

**Other user's files (Alert!):**
```javascript
fetch('http://localhost:5000/files/user2/read', {
    headers: { 'Authorization': 'YOUR_TOKEN_HERE' }
})
.then(r => r.json())
.then(data => console.log('Other files:', data));
```

**Step 4:** Watch dashboard at http://localhost:5001/dashboard

---

### Method 3: Manual Testing via curl

```bash
# Login as user1
curl -X POST http://localhost:5000/login ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"user1\",\"password\":\"user123\"}"

# Copy token, then:

# Own files - NO alert
curl -X GET http://localhost:5000/files/user1/read ^
  -H "Authorization: YOUR_TOKEN"

# Other user's files - ALERT!
curl -X GET http://localhost:5000/files/user2/read ^
  -H "Authorization: YOUR_TOKEN"

# Check alerts
type logs\alerts.json
```

---

## 📈 Dashboard Display After Rule 4 Triggers

### System Statistics:
```
┌─────────────────────────────────────┐
│ Total Tokens:    1                  │
│ Total Requests:  4                  │
│ Suspicious Alerts: 3                │ ← 3 alerts
│ Active Tokens:   1                  │
└─────────────────────────────────────┘
```

### Recent Alerts Table:
```
┌────────────────────────────────────────────────────────────────────────┐
│ Alert ID │ User  │ Type                       │ Endpoint        │ Sev  │
├──────────┼───────┼────────────────────────────┼─────────────────┼──────┤
│ ALERT003 │ user1 │ Unauthorized Resource Access│/files/user2/mod │ 🔴  │
│ ALERT002 │ user1 │ Unauthorized Resource Access│/files/user2/wri │ 🔴  │
│ ALERT001 │ user1 │ Unauthorized Resource Access│/files/user2/read│ 🔴  │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 🌍 Real-World Comparison

### This System:
```
user1 token → tries GET /files/user2/read
→ Rule 4 triggers
→ Alert: "Unauthorized Resource Access" (High)
```

### Real-World Examples:
```
1. Cloud Storage (AWS S3)
   User tries to access another user's bucket
   → AccessDenied + CloudTrail alert

2. Google Drive API
   Token tries to read another user's file
   → 403 Forbidden + Security alert

3. Hospital System
   Doctor tries to access another doctor's patient files
   → Access denied + Audit log alert
```

### Real-World Attacks This Detects:
```
1. Horizontal Privilege Escalation
   user1 trying to access user2's private data

2. Data Theft
   Attacker with stolen token trying to access all user files

3. Privacy Breach
   Unauthorized access to personal/sensitive files

4. Insider Threat
   Employee accessing colleague's confidential files
```

---

## ⚙️ Configuration

### Current Detection:
```python
# Triggers when accessing another user's files
if "/files/" in endpoint:
    accessed_user = path_parts[2]
    if accessed_user != user and role != "admin":
        generate_alert(...)
```

### Customizing:

**Add more protected paths:**
```python
protected_paths = ["/files/", "/documents/", "/private/"]
for path in protected_paths:
    if path in endpoint:
        # check user access
```

**Change severity based on action:**
```python
if "delete" in endpoint:
    severity = "Critical"
elif "write" in endpoint:
    severity = "High"
else:
    severity = "Medium"
```

---

## 🔧 Troubleshooting

### Problem: No alert generated

**Check 1:** Are you using user1 token to access user2 files?
```bash
# Must be accessing DIFFERENT user's files
# user1 token → /files/user2/read  ← CORRECT (triggers alert)
# user1 token → /files/user1/read  ← WRONG (own files, no alert)
```

**Check 2:** Check detection engine
```bash
type web_app\detection_engine.py | findstr "Unauthorized"
```

**Check 3:** Check activity logs
```bash
type logs\token_activity.json
```

### Problem: Alert not on dashboard

**Solution:**
1. Wait 5 seconds (auto-refresh)
2. Check `logs/alerts.json` directly
3. Hard refresh browser (Ctrl + F5)

---

## ✅ Success Checklist

- [ ] Logged in as user1
- [ ] Accessed own files → No alert
- [ ] Accessed user2 files → Alert generated
- [ ] Alert type is "Unauthorized Resource Access"
- [ ] Alert severity is "High"
- [ ] Alert description mentions "user2's files"
- [ ] Dashboard shows red alert
- [ ] Admin access to any files → No alert

---

## 🔗 Related Rules

| Rule | Relationship |
|------|-------------|
| Rule 3 | Scope Violation - accessing admin endpoints |
| Rule 6 | Abnormal endpoint access - similar concept |
| Rule 1 | Token theft often leads to unauthorized file access |

---

## 📋 Summary

| Property    | Details                                          |
|-------------|--------------------------------------------------|
| Rule Number | Rule 4                                           |
| Rule Name   | Unauthorized File Access                         |
| Trigger     | User accesses another user's `/files/` endpoint  |
| Severity    | 🔴 High                                          |
| Alert Type  | Unauthorized Resource Access                     |
| Test Script | `test_rule4_unauthorized_access.py`              |
| Real-World  | Data theft, privacy breach, insider threat       |

---

## 🚀 Quick Test Commands

```bash
# Automated (easiest)
python test_rule4_unauthorized_access.py

# Manual curl
curl -X POST http://localhost:5000/login ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"user1\",\"password\":\"user123\"}"

# Copy token then access user2 files:
curl -X GET http://localhost:5000/files/user2/read ^
  -H "Authorization: YOUR_TOKEN"

# Check results
type logs\alerts.json
start http://localhost:5001/dashboard
```

---

**Rule 4 detects unauthorized access to other users' private files!** 🔴🛡️
