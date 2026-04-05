# Manual Testing Guide for Rule 3: Scope Violation

## What This Rule Detects

**Trigger:** Non-admin user attempts to access admin endpoints
**Alert Type:** Scope Violation
**Severity:** High (Red)
**Description:** "User attempted admin endpoint without permission"

---

## Step 1: Login and Get Token

```bash
curl -X POST http://localhost:5000/login -H "Content-Type: application/json" -d "{\"username\":\"user1\",\"password\":\"user123\"}"
```

**Action:** Copy the token from the response!

---

## Step 2: Make Normal Request (No Alert)

### Test normal user access:

```bash
curl -X GET http://localhost:5000/files/user1/read -H "Authorization: YOUR_TOKEN_HERE"
```

**Expected Response:**
```json
{
  "message": "Reading files for user1",
  "status": "success"
}
```

**Status:** 200 OK, no alert generated

---

## Step 3: Attempt Admin Endpoint Access

### Try admin dashboard:

```bash
curl -X GET http://localhost:5000/admin/dashboard -H "Authorization: YOUR_TOKEN_HERE"
```

**Expected Response:**
```json
{
  "error": "Admin access required"
}
```

**Status:** 403 Forbidden, **alert generated**

### Try admin delete-user:

```bash
curl -X DELETE http://localhost:5000/admin/delete-user -H "Authorization: YOUR_TOKEN_HERE"
```

**Expected Response:**
```json
{
  "error": "Admin access required"
}
```

**Status:** 403 Forbidden, **alert generated**

### Try admin all-files:

```bash
curl -X GET http://localhost:5000/admin/all-files -H "Authorization: YOUR_TOKEN_HERE"
```

**Expected Response:**
```json
{
  "error": "Admin access required"
}
```

**Status:** 403 Forbidden, **alert generated**

---

## Step 4: Verify Alerts Were Generated

### Check alerts.json:

```bash
type logs\alerts.json
```

**Expected Output:**
```json
[
  {
    "alert_id": "ALERT001",
    "token": "abc123-...",
    "user": "user1",
    "type": "Scope Violation",
    "description": "User attempted admin endpoint without permission",
    "endpoint": "/admin/dashboard",
    "timestamp": "2024-01-15 14:30:45",
    "severity": "High"
  },
  {
    "alert_id": "ALERT002",
    "token": "abc123-...",
    "user": "user1",
    "type": "Scope Violation",
    "description": "User attempted admin endpoint without permission",
    "endpoint": "/admin/delete-user",
    "timestamp": "2024-01-15 14:30:46",
    "severity": "High"
  },
  {
    "alert_id": "ALERT003",
    "token": "abc123-...",
    "user": "user1",
    "type": "Scope Violation",
    "description": "User attempted admin endpoint without permission",
    "endpoint": "/admin/all-files",
    "timestamp": "2024-01-15 14:30:47",
    "severity": "High"
  }
]
```

### Check via Dashboard API:

```bash
curl http://localhost:5001/api/alerts
```

### View Dashboard:

Open: http://localhost:5001/dashboard

Look for:
- Alert Type: Scope Violation
- Severity: High (Red)
- Description: "User attempted admin endpoint without permission"
- Multiple alerts for different admin endpoints

---

## Step 5: Verify Admin Access Works (No Alert)

### Login as admin:

```bash
curl -X POST http://localhost:5000/login -H "Content-Type: application/json" -d "{\"username\":\"admin\",\"password\":\"admin123\"}"
```

**Action:** Copy the admin token!

### Test admin access:

```bash
curl -X GET http://localhost:5000/admin/dashboard -H "Authorization: ADMIN_TOKEN_HERE"
```

**Expected Response:**
```json
{
  "message": "Admin dashboard access granted"
}
```

**Status:** 200 OK, **no alert generated**

---

## Understanding the Detection Logic

```python
# From detection_engine.py

def analyze_activity(log_entry, all_logs):
    # ... other rules ...
    
    # Rule 3: Scope Violation
    if "admin" in endpoint and log_entry["role"] != "admin":
        generate_alert(token, user, "Scope Violation", 
                      "User attempted admin endpoint without permission", 
                      endpoint, "High")
```

### **Detection Flow:**

```
User Request → Check Endpoint → Verify Role → Generate Alert
     ↓             ↓              ↓              ↓
  /admin/*     Contains "admin"  role != "admin"  Scope Violation
```

---

## Troubleshooting

### **No Alerts Generated:**
- Check that detection_engine.py is being called
- Verify logs/token_activity.json has entries
- Ensure endpoint contains "admin" substring
- Confirm user role is not "admin"

### **False Positives:**
- Admin endpoints should only be accessible by admin role
- Check user role assignment in authentication
- Verify endpoint naming conventions

### **Multiple Alerts:**
- Each admin endpoint access generates separate alert
- This is expected behavior for comprehensive logging
- Alerts help track attack patterns

---

## Expected Test Results

**✅ Success Criteria:**
- 3 alerts generated for 3 admin endpoint attempts
- All alerts have type "Scope Violation"
- All alerts have severity "High"
- Admin access works without alerts
- Normal user access works without alerts

**❌ Failure Indicators:**
- No alerts for admin endpoint attempts
- Alerts for normal user operations
- Admin access generates alerts
- Wrong alert types or severities