# Manual Testing Guide for Rule 2: High Request Frequency

## What This Rule Detects

**Trigger:** More than 20 requests from the same token
**Alert Type:** API Abuse
**Severity:** Medium (Orange)
**Description:** "Excessive requests detected: X requests"

---

## Step 1: Login and Get Token

```bash
curl -X POST http://localhost:5000/login -H "Content-Type: application/json" -d "{\"username\":\"user1\",\"password\":\"user123\"}"
```

**Action:** Copy the token from the response!

---

## Step 2: Make 25 Rapid Requests

### Windows (Command Prompt):

```bash
for /L %i in (1,1,25) do curl -X GET http://localhost:5000/files/user1/read -H "Authorization: YOUR_TOKEN_HERE"
```

### Windows (PowerShell):

```powershell
1..25 | ForEach-Object { curl -X GET http://localhost:5000/files/user1/read -H "Authorization: YOUR_TOKEN_HERE" }
```

### Linux/Mac:

```bash
for i in {1..25}; do curl -X GET http://localhost:5000/files/user1/read -H "Authorization: YOUR_TOKEN_HERE"; done
```

**Replace `YOUR_TOKEN_HERE` with your actual token!**

---

## Step 3: Verify Alert Was Generated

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
    "type": "API Abuse",
    "description": "Excessive requests detected: 25 requests",
    "endpoint": "/files/user1/read",
    "timestamp": "2024-01-15 14:30:45",
    "severity": "Medium"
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
- Alert Type: API Abuse
- Severity: Medium (Orange)
- Description: "Excessive requests detected: 25 requests"

---

## Step 4: Check Activity Logs

```bash
type logs\token_activity.json
```

**Look for:** Multiple entries with the same token (should be 25+)

---

## Understanding the Detection Logic

```python
# From detection_engine.py

# Count all requests from this token
token_logs = [log for log in all_logs if log["token"] == token]

# If more than 20 requests, generate alert
if len(token_logs) > 20:
    generate_alert(token, user, "API Abuse", 
                  f"Excessive requests detected: {len(token_logs)} requests", 
                  endpoint, "Medium")
```

**Threshold:** 20 requests
**Your test:** 25 requests
**Result:** Alert triggered! ✅

---

## Quick Test (Copy-Paste Ready)

```bash
# 1. Login
curl -X POST http://localhost:5000/login -H "Content-Type: application/json" -d "{\"username\":\"user1\",\"password\":\"user123\"}"

# 2. Copy token, replace YOUR_TOKEN below

# 3. Make 25 requests (Windows CMD)
for /L %i in (1,1,25) do curl -X GET http://localhost:5000/files/user1/read -H "Authorization: YOUR_TOKEN"

# 4. Check alerts
type logs\alerts.json

# 5. View dashboard
start http://localhost:5001/dashboard
```

---

## Troubleshooting

### Problem: No alert generated

**Check:**
1. Did you make more than 20 requests?
2. Are you using the same token for all requests?
3. Is detection engine running?

**Verify request count:**
```bash
curl http://localhost:5001/api/activity
```

Count how many entries have your token.

### Problem: Loop command not working

**Windows CMD:** Use `for /L %i in (1,1,25) do ...`
**PowerShell:** Use `1..25 | ForEach-Object { ... }`
**Git Bash:** Use `for i in {1..25}; do ...; done`

---

## Success Indicators

✅ Made 25+ requests with same token
✅ Alert appears in logs/alerts.json
✅ Alert type is "API Abuse"
✅ Alert severity is "Medium"
✅ Dashboard shows orange-colored alert
✅ Activity logs show 25+ entries with same token

---

## Real-World Scenario

This rule detects:
- **Bot attacks** - Automated scripts making rapid requests
- **Data scraping** - Extracting large amounts of data
- **Brute force attempts** - Trying multiple operations quickly
- **DoS attacks** - Overwhelming the API with requests

**Example:**
```
Legitimate user: 5-10 requests per minute
Malicious bot: 100+ requests per minute
→ Alert triggered!
```
