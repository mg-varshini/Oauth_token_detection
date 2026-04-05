# Rule 2: High Request Frequency (API Abuse) Detection

## 📋 Overview

**Rule 2** detects when a single token makes an excessive number of API requests in a short period, indicating potential API abuse, bot activity, or denial-of-service attempts.

---

## 🎯 Detection Criteria

| Property | Value |
|----------|-------|
| **Rule Name** | High Request Frequency |
| **Alert Type** | API Abuse |
| **Trigger Condition** | More than 20 requests from same token |
| **Severity Level** | 🟠 Medium |
| **Detection Method** | Request counting per token |

---

## 🔍 What This Rule Detects

### **Suspicious Behaviors:**

1. **Bot Attacks**
   - Automated scripts making rapid requests
   - Web scrapers extracting data
   - Credential stuffing attempts

2. **Data Scraping**
   - Extracting large amounts of data quickly
   - Unauthorized data harvesting
   - Competitive intelligence gathering

3. **Brute Force Attempts**
   - Trying multiple operations rapidly
   - Testing different endpoints
   - Exploring API functionality

4. **Denial of Service (DoS)**
   - Overwhelming the API with requests
   - Resource exhaustion attacks
   - Service disruption attempts

---

## 💡 How It Works

### **Detection Logic:**

```python
# From detection_engine.py

def analyze_activity(log_entry, all_logs):
    token = log_entry["token"]
    user = log_entry["user"]
    endpoint = log_entry["endpoint"]
    
    # Get all requests from this token
    token_logs = [log for log in all_logs if log["token"] == token]
    
    # Rule 2: High Request Frequency
    if len(token_logs) > 20:  # Threshold: 20 requests
        generate_alert(
            token, 
            user, 
            "API Abuse",
            f"Excessive requests detected: {len(token_logs)} requests",
            endpoint,
            "Medium"
        )
```

### **Step-by-Step Process:**

```
1. User makes API request with token
   ↓
2. Request logged to logs/token_activity.json
   ↓
3. Detection engine counts all requests from this token
   ↓
4. If count > 20:
   - Generate alert
   - Store in logs/alerts.json
   - Dashboard displays alert
```

---

## 🧪 Testing Methods

### **Method 1: Automated Test Script (Recommended)**

**Run:**
```bash
python test_rule2_high_frequency.py
```

**What it does:**
- Logs in as user1
- Makes 25 rapid requests automatically
- Verifies alert generation
- Displays detailed results

**Expected Output:**
```
======================================================================
TESTING RULE 2: HIGH REQUEST FREQUENCY (API ABUSE)
======================================================================

Step 1: Logging in as user1...
✓ Login successful!
  Token: abc123-def456-ghi789...

Step 2: Making 25 rapid requests...
Progress:
  ✓ 5/25 requests completed
  ✓ 10/25 requests completed
  ✓ 15/25 requests completed
  ✓ 20/25 requests completed
  ✓ 25/25 requests completed

✓ Completed 25/25 requests
  🚨 ALERT SHOULD BE GENERATED (threshold: 20 requests)

Step 3: Checking for alerts...
✓ Found 1 alert(s)!

  🟠 ALERT DETAILS:
  ┌──────────────────────────────────────────────────────────────────┐
  │ Alert ID:     ALERT001                                           │
  │ Type:         API Abuse                                          │
  │ User:         user1                                              │
  │ Description:  Excessive requests detected: 25 requests           │
  │ Endpoint:     /files/user1/read                                  │
  │ Severity:     Medium                                             │
  │ Timestamp:    2024-01-15 14:30:45                                │
  └──────────────────────────────────────────────────────────────────┘

✅ SUCCESS! Rule 2 (High Request Frequency) is working correctly!
```

---

### **Method 2: Manual Testing with curl**

#### **Step 1: Login and Get Token**

```bash
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"user1\",\"password\":\"user123\"}"
```

**Response:**
```json
{
  "user": "user1",
  "role": "user",
  "scope": ["read", "write"],
  "token": "abc123-def456-ghi789-..."
}
```

**Action:** Copy the token!

---

#### **Step 2: Make 25 Rapid Requests**

**Windows Command Prompt:**
```bash
for /L %i in (1,1,25) do curl -X GET http://localhost:5000/files/user1/read -H "Authorization: YOUR_TOKEN_HERE"
```

**Windows PowerShell:**
```powershell
1..25 | ForEach-Object { 
    curl -X GET http://localhost:5000/files/user1/read -H "Authorization: YOUR_TOKEN_HERE"
    Write-Host "Request $_ completed"
}
```

**Linux/Mac/Git Bash:**
```bash
for i in {1..25}; do 
    curl -X GET http://localhost:5000/files/user1/read -H "Authorization: YOUR_TOKEN_HERE"
    echo "Request $i completed"
done
```

**Replace `YOUR_TOKEN_HERE` with your actual token!**

---

#### **Step 3: Verify Alert Generation**

**Check alerts.json file:**
```bash
# Windows
type logs\alerts.json

# Linux/Mac
cat logs/alerts.json
```

**Expected Content:**
```json
[
  {
    "alert_id": "ALERT001",
    "token": "abc123-def456-ghi789-...",
    "user": "user1",
    "type": "API Abuse",
    "description": "Excessive requests detected: 25 requests",
    "endpoint": "/files/user1/read",
    "timestamp": "2024-01-15 14:30:45",
    "severity": "Medium"
  }
]
```

**Check via Dashboard API:**
```bash
curl http://localhost:5001/api/alerts
```

**View in Browser:**
```
http://localhost:5001/dashboard
```

---

### **Method 3: PowerShell Script**

```powershell
# Login
$loginBody = @{
    username = "user1"
    password = "user123"
} | ConvertTo-Json

$response = Invoke-RestMethod -Uri "http://localhost:5000/login" `
    -Method Post `
    -Body $loginBody `
    -ContentType "application/json"

$token = $response.token
Write-Host "Token obtained: $($token.Substring(0,30))..."

# Make 25 requests
Write-Host "`nMaking 25 rapid requests..."
1..25 | ForEach-Object {
    $headers = @{Authorization = $token}
    Invoke-RestMethod -Uri "http://localhost:5000/files/user1/read" -Headers $headers
    Write-Host "Request $_ completed"
}

Write-Host "`nChecking alerts..."
$alerts = Invoke-RestMethod -Uri "http://localhost:5001/api/alerts"
$alerts | Where-Object {$_.type -eq "API Abuse"} | Format-Table
```

---

## 📊 Alert Structure

### **Generated Alert Object:**

```json
{
  "alert_id": "ALERT001",
  "token": "abc123-def456-ghi789-jkl012",
  "user": "user1",
  "type": "API Abuse",
  "description": "Excessive requests detected: 25 requests",
  "endpoint": "/files/user1/read",
  "timestamp": "2024-01-15 14:30:45",
  "severity": "Medium"
}
```

### **Field Descriptions:**

| Field | Description | Example |
|-------|-------------|---------|
| `alert_id` | Unique alert identifier | ALERT001 |
| `token` | Token that triggered alert | abc123-def456... |
| `user` | Username associated with token | user1 |
| `type` | Type of abuse detected | API Abuse |
| `description` | Detailed description | Excessive requests detected: 25 requests |
| `endpoint` | Last endpoint accessed | /files/user1/read |
| `timestamp` | When alert was generated | 2024-01-15 14:30:45 |
| `severity` | Alert severity level | Medium |

---

## 📈 Dashboard Display

### **System Statistics Panel:**
```
┌─────────────────────────────────────┐
│ Total Tokens: 1                     │
│ Total Requests: 25                  │ ← Shows high count
│ Suspicious Alerts: 1                │ ← Alert generated
│ Active Tokens: 1                    │
└─────────────────────────────────────┘
```

### **Recent Alerts Table:**
```
┌────────────────────────────────────────────────────────────────────┐
│ Alert ID │ User  │ Type      │ Endpoint           │ Severity │ Time │
├──────────┼───────┼───────────┼────────────────────┼──────────┼──────┤
│ ALERT001 │ user1 │ API Abuse │ /files/user1/read  │ Medium   │14:30 │
└────────────────────────────────────────────────────────────────────┘
```
**Color:** 🟠 Orange (Medium severity)

### **Recent Activity Panel:**
```
┌──────────────────────────────────────────────────────────────┐
│ User  │ Endpoint           │ IP        │ Device │ Method │ Time │
├───────┼────────────────────┼───────────┼────────┼────────┼──────┤
│ user1 │ /files/user1/read  │ 127.0.0.1 │ curl   │ GET    │14:30 │
│ user1 │ /files/user1/read  │ 127.0.0.1 │ curl   │ GET    │14:30 │
│ user1 │ /files/user1/read  │ 127.0.0.1 │ curl   │ GET    │14:30 │
│ ...   │ ...                │ ...       │ ...    │ ...    │ ...  │
└──────────────────────────────────────────────────────────────┘
```
**Shows:** Multiple rapid requests from same user

---

## 🎯 Real-World Examples

### **Example 1: Legitimate User**
```
User: John (web browser)
Requests per minute: 5-10
Pattern: Normal browsing
Result: ✅ No alert
```

### **Example 2: Data Scraper Bot**
```
User: Attacker (automated script)
Requests per minute: 100+
Pattern: Rapid sequential requests
Result: 🚨 Alert triggered - "API Abuse"
```

### **Example 3: Mobile App Bug**
```
User: Mobile app with bug
Requests per minute: 50
Pattern: Infinite retry loop
Result: 🚨 Alert triggered - "API Abuse"
```

### **Example 4: Load Testing**
```
User: Developer testing
Requests per minute: 200
Pattern: Intentional load test
Result: 🚨 Alert triggered - Expected behavior
```

---

## ⚙️ Configuration

### **Current Threshold:**
```python
# In detection_engine.py
if len(token_logs) > 20:  # ← Threshold
```

### **Adjusting the Threshold:**

**For stricter detection (more sensitive):**
```python
if len(token_logs) > 10:  # Triggers after 10 requests
```

**For looser detection (less sensitive):**
```python
if len(token_logs) > 50:  # Triggers after 50 requests
```

**Recommended thresholds by use case:**
- **High security:** 10-15 requests
- **Normal security:** 20-30 requests
- **Development/testing:** 50-100 requests

---

## 🔧 Troubleshooting

### **Problem: No alert generated**

**Possible causes:**
1. Made fewer than 21 requests
2. Using different tokens for each request
3. Detection engine not running
4. Logs directory doesn't exist

**Solutions:**
```bash
# 1. Verify request count
curl http://localhost:5001/api/activity

# 2. Check if using same token
type logs\token_activity.json

# 3. Restart user app
cd web_app
python app.py

# 4. Create logs directory
mkdir logs
```

---

### **Problem: Alert generated too early**

**Cause:** Threshold too low or previous requests counted

**Solution:**
```bash
# Clear logs and start fresh
del logs\token_activity.json
del logs\alerts.json
echo [] > logs\token_activity.json
echo [] > logs\alerts.json
```

---

### **Problem: Loop command not working**

**Windows CMD:**
```bash
for /L %i in (1,1,25) do curl ...
```

**PowerShell:**
```powershell
1..25 | ForEach-Object { curl ... }
```

**Git Bash:**
```bash
for i in {1..25}; do curl ...; done
```

---

## ✅ Success Checklist

After testing, verify:

- [ ] Made 25+ requests with same token
- [ ] Alert appears in `logs/alerts.json`
- [ ] Alert type is "API Abuse"
- [ ] Alert severity is "Medium"
- [ ] Alert description mentions request count
- [ ] Dashboard shows orange-colored alert
- [ ] Activity logs show multiple entries with same token
- [ ] Statistics panel shows increased request count

---

## 📝 Testing Checklist

**Before testing:**
- [ ] Both services running (ports 5000 and 5001)
- [ ] Logs directory exists
- [ ] Dashboard accessible

**During testing:**
- [ ] Login successful
- [ ] Token obtained
- [ ] 25 requests completed
- [ ] No errors in terminal

**After testing:**
- [ ] Alert in logs/alerts.json
- [ ] Alert visible on dashboard
- [ ] Activity logs updated
- [ ] Statistics updated

---

## 🎓 Learning Points

### **Why 20 requests?**
- Balance between false positives and detection
- Typical user makes 5-10 requests per session
- 20+ indicates automated behavior

### **Why Medium severity?**
- Not as critical as unauthorized access (High)
- Still indicates suspicious behavior
- Requires investigation but not immediate action

### **What happens after alert?**
- Alert stored permanently
- Security team notified
- Can investigate user behavior
- May block token if confirmed abuse

---

## 🔗 Related Rules

| Rule | Relationship |
|------|--------------|
| **Rule 1** | Multiple IP Usage - Often occurs together with high frequency |
| **Rule 5** | Suspicious Device - Bots often have distinctive user-agents |
| **Rule 3** | Scope Violation - Attackers may try many endpoints rapidly |

---

## 📚 Additional Resources

- **Test Script:** `test_rule2_high_frequency.py`
- **Manual Guide:** `RULE2_MANUAL_TEST.md`
- **Detection Engine:** `web_app/detection_engine.py`
- **Dashboard:** http://localhost:5001/dashboard
- **Main Documentation:** `README.md`

---

## 🚀 Quick Start Commands

```bash
# Automated test (easiest)
python test_rule2_high_frequency.py

# Manual test
curl -X POST http://localhost:5000/login -H "Content-Type: application/json" -d "{\"username\":\"user1\",\"password\":\"user123\"}"
# Copy token, then:
for /L %i in (1,1,25) do curl -X GET http://localhost:5000/files/user1/read -H "Authorization: YOUR_TOKEN"

# Check results
type logs\alerts.json
start http://localhost:5001/dashboard
```

---

**Rule 2 is now fully documented and ready to test!** 🎯
