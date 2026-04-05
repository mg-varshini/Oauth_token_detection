# Rule 5: Suspicious Device Usage Detection

## 📋 Overview

**Rule 5** detects when a single token is used from **multiple different devices or User-Agents**. This indicates the token may have been stolen and is being used by an automated script or a different machine than the original user.

---

## 🎯 Detection Criteria

| Property | Value |
|----------|-------|
| **Rule Name** | Suspicious Device Usage |
| **Alert Type** | Access Context Anomaly |
| **Trigger Condition** | Token used with more than 1 unique User-Agent AND current agent contains `python` |
| **Severity Level** | 🟠 Medium |
| **Detection Method** | User-Agent tracking per token |

---

## 🔍 What This Rule Detects

### **Suspicious Behaviors:**

1. **Token Theft + Script Abuse**
   - User logs in via browser
   - Attacker steals token and uses it in a Python script
   - Different User-Agent detected → Alert!

2. **Automated Scraping After Manual Login**
   - User authenticates manually
   - Switches to automated tool to extract data
   - Device change detected → Alert!

3. **Credential Sharing**
   - Token shared between multiple machines
   - Different environments using same token
   - Context anomaly detected → Alert!

---

## 💡 How It Works

### **Detection Code (from `detection_engine.py`):**

```python
# Rule 5: Suspicious Device Usage
user_agents = set([log["user_agent"] for log in token_logs])
if len(user_agents) > 1 and "python" in user_agent.lower():
    generate_alert(
        token, user,
        "Access Context Anomaly",
        "Suspicious device change detected (automated script)",
        endpoint,
        "Medium"
    )
```

### **Logic in Simple Words:**

```
IF this token has been used with more than 1 unique User-Agent
AND the current request is from a Python script
THEN → Generate Access Context Anomaly Alert!
```

### **Detection Flow:**

```
Request arrives with token + User-Agent
            ↓
Collect all User-Agents seen for this token
            ↓
Count unique User-Agents
            ↓
More than 1 unique User-Agent?
            ↓
    YES ────────────────────────────────┐
            ↓                           │
    NO → No alert                       ↓
                            Is current agent "python"?
                                        ↓
                            YES → 🚨 Generate Alert!
                                        ↓
                            NO  → No alert
```

---

## 📊 Scenarios

### Scenario 1: Browser then Python script ❌
```
Request 1: Token abc123 + User-Agent: Mozilla/5.0
Request 2: Token abc123 + User-Agent: python-requests/2.31.0

Unique agents: 2 → MORE THAN 1 ✓
Current agent: python-requests → contains "python" ✓

Result: 🚨 ALERT - Access Context Anomaly (Medium)
```

### Scenario 2: Consistent browser usage ✅
```
Request 1: Token abc123 + User-Agent: Mozilla/5.0
Request 2: Token abc123 + User-Agent: Mozilla/5.0
Request 3: Token abc123 + User-Agent: Mozilla/5.0

Unique agents: 1 → NOT more than 1 ✗

Result: ✅ NO ALERT - Normal usage
```

### Scenario 3: Multiple Python scripts ✅
```
Request 1: Token abc123 + User-Agent: python-requests/2.28.0
Request 2: Token abc123 + User-Agent: python-requests/2.31.0

Unique agents: 2 → MORE THAN 1 ✓
Current agent: python-requests → contains "python" ✓

Result: 🚨 ALERT - Access Context Anomaly (Medium)
```

### Scenario 4: curl only ✅
```
Request 1: Token abc123 + User-Agent: curl/8.1.0
Request 2: Token abc123 + User-Agent: curl/8.1.0

Unique agents: 1 → NOT more than 1 ✗

Result: ✅ NO ALERT
```

---

## 📝 Alert Object Generated

```json
{
  "alert_id": "ALERT001",
  "token": "abc123-def456-ghi789",
  "user": "user1",
  "type": "Access Context Anomaly",
  "description": "Suspicious device change detected (automated script)",
  "endpoint": "/files/user1/read",
  "timestamp": "2024-01-15 14:30:45",
  "severity": "Medium"
}
```

---

## 🧪 Testing Methods

### Method 1: Automated Test Script (Recommended)

```bash
python test_rule5_suspicious_device.py
```

**Expected Output:**
```
======================================================================
TESTING RULE 5: SUSPICIOUS DEVICE USAGE DETECTION
======================================================================

Step 1: Logging in as user1...
✓ Login successful!
  User:  user1
  Role:  user
  Token: abc123-def456...

Step 2: Making request with browser User-Agent (no alert yet)...
✓ GET /files/user1/read → Status: 200
  User-Agent: Mozilla/5.0 (browser)
  ✅ No alert yet (only 1 device seen)

Step 3: Making request with python-requests User-Agent (ALERT expected!)...
✓ GET /files/user1/read → Status: 200
  User-Agent: python-requests/2.31.0 (automated script)
  🚨 ALERT should be generated!

Step 6: Checking for alerts...
✓ Found 1 alert(s)!

  🟠 ALERT DETAILS:
  ┌──────────────────────────────────────────────────────────────────┐
  │ Alert ID:     ALERT001                                           │
  │ Type:         Access Context Anomaly                             │
  │ User:         user1                                              │
  │ Description:  Suspicious device change detected (automated...)   │
  │ Endpoint:     /files/user1/read                                  │
  │ Severity:     Medium                                             │
  │ Timestamp:    2024-01-15 14:30:45                                │
  └──────────────────────────────────────────────────────────────────┘

✅ SUCCESS! Rule 5 (Suspicious Device Usage) is working correctly!
```

---

### Method 2: Manual Testing with curl

#### Step 1: Login and get token
```bash
curl -X POST http://localhost:5000/login ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"user1\",\"password\":\"user123\"}"
```
**Copy the token!**

#### Step 2: First request — browser User-Agent
```bash
curl -X GET http://localhost:5000/files/user1/read ^
  -H "Authorization: YOUR_TOKEN_HERE" ^
  -H "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
```

#### Step 3: Second request — Python User-Agent (triggers alert)
```bash
curl -X GET http://localhost:5000/files/user1/read ^
  -H "Authorization: YOUR_TOKEN_HERE" ^
  -H "User-Agent: python-requests/2.31.0"
```

#### Step 4: Check alerts
```bash
curl http://localhost:5001/api/alerts
type logs\alerts.json
```

---

### Method 3: PowerShell Script

```powershell
# Login
$body = '{"username":"user1","password":"user123"}'
$response = Invoke-RestMethod -Uri "http://localhost:5000/login" `
    -Method Post -Body $body -ContentType "application/json"
$token = $response.token
Write-Host "Token: $($token.Substring(0,30))..."

# Request 1 - Browser
$headers1 = @{
    Authorization = $token
    "User-Agent"  = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}
Invoke-RestMethod -Uri "http://localhost:5000/files/user1/read" -Headers $headers1
Write-Host "Request 1 done (browser)"

# Request 2 - Python script (triggers alert)
$headers2 = @{
    Authorization = $token
    "User-Agent"  = "python-requests/2.31.0"
}
Invoke-RestMethod -Uri "http://localhost:5000/files/user1/read" -Headers $headers2
Write-Host "Request 2 done (python script) - alert should trigger!"

# Check alerts
Start-Sleep 1
$alerts = Invoke-RestMethod -Uri "http://localhost:5001/api/alerts"
$alerts | Where-Object {$_.type -eq "Access Context Anomaly"} | Format-Table
```

---

## 📈 Dashboard Display After Rule 5 Triggers

### Recent Alerts Panel:
```
┌──────────────────────────────────────────────────────────────────────┐
│ Severity │ Type                  │ User  │ Endpoint          │ Time  │
├──────────┼───────────────────────┼───────┼───────────────────┼───────┤
│ 🟠 Medium│ Access Context Anomaly│ user1 │ /files/user1/read │ 14:30 │
└──────────────────────────────────────────────────────────────────────┘
```
**Color:** 🟠 Orange (Medium severity)

---

## 🌍 Real-World Comparison

### This System:
```
user1 logs in via browser → token issued
Attacker steals token → uses python script
Different User-Agent detected → Alert!
```

### Real-World (e.g., AWS, Google OAuth):
```
Token issued to web app (User-Agent: Chrome)
Same token used by API client (User-Agent: boto3)
→ Anomaly detected
→ Token flagged / revoked
→ Security team notified
```

---

## ⚙️ Configuration

### Current Detection Threshold:
```python
# Triggers when:
# 1. More than 1 unique User-Agent for this token
# 2. Current request is from a Python script
if len(user_agents) > 1 and "python" in user_agent.lower():
```

### Customizing — detect ANY agent change:
```python
if len(user_agents) > 1:
    generate_alert(token, user, "Access Context Anomaly",
                   f"Token used from {len(user_agents)} different devices",
                   endpoint, "Medium")
```

### Customizing — stricter (flag on first change):
```python
previous_agents = set(log["user_agent"] for log in token_logs[:-1])
if user_agent not in previous_agents and len(previous_agents) > 0:
    generate_alert(...)
```

---

## 🔧 Troubleshooting

### Problem: No alert generated

**Check 1:** Did you use two different User-Agents with the same token?
```bash
# Must use SAME token for both requests
# Request 1: User-Agent: Mozilla
# Request 2: User-Agent: python-requests  ← must contain "python"
```

**Check 2:** Is the second User-Agent containing "python"?
```python
# Rule only triggers if "python" is in the user_agent string
"python" in user_agent.lower()
```

**Check 3:** Check the activity log
```bash
type logs\token_activity.json
# Look for entries with same token but different user_agent values
```

### Problem: Alert not on dashboard
1. Wait 5 seconds (auto-refresh)
2. Hard refresh browser (Ctrl + F5)
3. Check `logs/alerts.json` directly

---

## ✅ Success Checklist

- [ ] Logged in as user1
- [ ] Made request with browser User-Agent (Mozilla)
- [ ] Made request with python User-Agent (same token)
- [ ] Alert type is "Access Context Anomaly"
- [ ] Alert severity is "Medium"
- [ ] Dashboard shows orange alert
- [ ] user2 consistent requests produced no alert

---

## 🔗 Related Rules

| Rule | Relationship |
|------|-------------|
| Rule 1 | Multiple IPs often accompanies device changes |
| Rule 2 | Automated scripts also cause high request frequency |
| Rule 3 | Stolen tokens may also attempt scope violations |

---

## 📋 Summary

| Property    | Details                                              |
|-------------|------------------------------------------------------|
| Rule Number | Rule 5                                               |
| Rule Name   | Suspicious Device Usage                              |
| Trigger     | Token used with 2+ User-Agents, current one is Python |
| Severity    | 🟠 Medium                                            |
| Alert Type  | Access Context Anomaly                               |
| Test Script | `test_rule5_suspicious_device.py`                    |
| Real-World  | Token theft, credential sharing, automated abuse     |

---

**Rule 5 catches attackers who steal tokens and use them in automated scripts!** 🟠🛡️
