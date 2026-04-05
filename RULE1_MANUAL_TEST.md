# Manual Testing Guide for Rule 1: Multiple IP Usage

## Prerequisites

Make sure both services are running:
- User App: http://localhost:5000
- Dashboard: http://localhost:5001/dashboard

---

## Step 1: Login and Get Token

```bash
curl -X POST http://localhost:5000/login -H "Content-Type: application/json" -d "{\"username\":\"user1\",\"password\":\"user123\"}"
```

**Expected Response:**
```json
{
  "user": "user1",
  "role": "user",
  "scope": ["read", "write"],
  "token": "abc123-def456-ghi789-..."
}
```

**Action:** Copy the token value!

---

## Step 2: Make Request from IP 1 (192.168.1.10)

Replace `YOUR_TOKEN_HERE` with your actual token:

```bash
curl -X GET http://localhost:5000/files/user1/read -H "Authorization: YOUR_TOKEN_HERE" -H "X-Forwarded-For: 192.168.1.10"
```

**Expected Response:**
```json
{
  "message": "Reading files for user1",
  "status": "success"
}
```

**Status:** ✅ No alert yet (only 1 IP)

---

## Step 3: Make Request from IP 2 (45.77.21.90) - DIFFERENT IP

Use the SAME token but DIFFERENT IP:

```bash
curl -X GET http://localhost:5000/files/user1/read -H "Authorization: YOUR_TOKEN_HERE" -H "X-Forwarded-For: 45.77.21.90"
```

**Expected Response:**
```json
{
  "message": "Reading files for user1",
  "status": "success"
}
```

**Status:** 🚨 ALERT GENERATED! (Multiple IP Usage detected)

---

## Step 4: Verify Alert Was Generated

### Method 1: Check alerts.json file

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
    "type": "Multiple IP Usage",
    "description": "Token used from 2 different IP addresses",
    "endpoint": "/files/user1/read",
    "timestamp": "2024-01-15 14:30:45",
    "severity": "High"
  }
]
```

### Method 2: Check via Dashboard API

```bash
curl http://localhost:5001/api/alerts
```

### Method 3: View Dashboard in Browser

Open: http://localhost:5001/dashboard

Look for alert in "Recent Alerts" table:
- Alert Type: Multiple IP Usage
- Severity: High (Red)
- User: user1

---

## Step 5: Check Activity Logs

```bash
type logs\token_activity.json
```

**Look for entries with:**
- Same token
- Different IPs (192.168.1.10 and 45.77.21.90)

---

## Additional Tests

### Test with 3rd IP:

```bash
curl -X GET http://localhost:5000/files/user1/read -H "Authorization: YOUR_TOKEN_HERE" -H "X-Forwarded-For: 203.0.113.50"
```

**Result:** Another alert may be generated showing "3 different IP addresses"

---

## Troubleshooting

### Problem: No alert generated

**Check:**
1. Both services running?
2. Middleware modified correctly?
3. User app restarted after modification?
4. Using different IPs in X-Forwarded-For header?

**Verify middleware change:**
```bash
type web_app\middleware.py | findstr "X-Forwarded-For"
```

Should show:
```
ip = request.headers.get('X-Forwarded-For', request.remote_addr)
```

### Problem: Same IP in logs

**Solution:** Make sure you're using DIFFERENT IPs:
- First request: `X-Forwarded-For: 192.168.1.10`
- Second request: `X-Forwarded-For: 45.77.21.90`

---

## Success Indicators

✅ Alert appears in logs/alerts.json
✅ Alert type is "Multiple IP Usage"
✅ Alert severity is "High"
✅ Dashboard shows the alert (within 5 seconds)
✅ Activity logs show same token with different IPs

---

## Quick Test Commands (Copy-Paste Ready)

```bash
# 1. Login
curl -X POST http://localhost:5000/login -H "Content-Type: application/json" -d "{\"username\":\"user1\",\"password\":\"user123\"}"

# 2. Copy token, then replace YOUR_TOKEN in commands below

# 3. Request from IP 1
curl -X GET http://localhost:5000/files/user1/read -H "Authorization: YOUR_TOKEN" -H "X-Forwarded-For: 192.168.1.10"

# 4. Request from IP 2 (triggers alert)
curl -X GET http://localhost:5000/files/user1/read -H "Authorization: YOUR_TOKEN" -H "X-Forwarded-For: 45.77.21.90"

# 5. Check alerts
curl http://localhost:5001/api/alerts

# 6. View dashboard
start http://localhost:5001/dashboard
```