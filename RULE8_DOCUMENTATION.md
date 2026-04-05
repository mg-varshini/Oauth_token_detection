# Rule 8: Token Usage After Expiry Detection

## 📋 Overview

**Rule 8** detects when a request is made using a token that has already
**expired**. This catches replay attacks and stolen token reuse — where
an attacker holds onto a captured token and tries to use it later.

---

## 🎯 Detection Criteria

| Property | Value |
|----------|-------|
| **Rule Name** | Token Usage After Expiry |
| **Alert Type** | Expired Token Usage |
| **Trigger Condition** | Request made with token past its `expires_at` time |
| **Severity Level** | 🔴 High |
| **Token Lifetime** | 30 minutes (configurable) |
| **Response** | Alert generated + 401 Unauthorized returned |

---

## 💡 How It Works

### Token Generation (from `token_manager.py`):

```python
TOKEN_EXPIRY_MINUTES = 30

def generate_token(username, role, scope):
    issued_at  = datetime.now()
    token_data = {
        ...
        "timestamp":  issued_at.isoformat(),
        "expires_at": (issued_at + timedelta(minutes=30)).isoformat()
    }
```

Every token gets an `expires_at` timestamp set 30 minutes in the future.

### Detection Code (from `detection_engine.py`):

```python
# Rule 8: Token Usage After Expiry
if token_data is not None:
    expires_at = datetime.fromisoformat(token_data["expires_at"])
    if datetime.now() > expires_at:
        generate_alert(token, user, "Expired Token Usage",
                       f"Request made with token expired at {token_data['expires_at']}",
                       endpoint, "High")
```

### Middleware Flow (from `middleware.py`):

```python
# Log and alert BEFORE blocking — so the attempt is recorded
log_entry = monitor.log_activity(...)
detection_engine.analyze_activity(log_entry, all_logs, token_data)

# Block expired token after logging
if token_manager.is_token_expired(token_data):
    return jsonify({"error": "Token expired"}), 401
```

The alert is generated **before** the 401 is returned, ensuring the
attempt is always recorded even though the request is blocked.

### Logic in Simple Words:

```
IF current time > token's expires_at
THEN → Generate Expired Token Usage Alert
     → Return 401 Unauthorized
```

---

## 📊 Scenarios

### Scenario 1: Valid token request ✅
```
Token issued:  14:00:00
expires_at:    14:30:00
Request at:    14:15:00

Current time (14:15) < expires_at (14:30)

Result: ✅ NO ALERT — request processed normally
```

### Scenario 2: Expired token request ❌
```
Token issued:  14:00:00
expires_at:    14:30:00
Request at:    14:45:00

Current time (14:45) > expires_at (14:30)

Result: 🚨 ALERT - Expired Token Usage (High)
        401 Unauthorized returned
```

### Scenario 3: Replay attack ❌
```
Attacker captures token at 14:00
Token expires at 14:30
Attacker tries to use it at 15:00

Current time (15:00) > expires_at (14:30)

Result: 🚨 ALERT - Expired Token Usage (High)
        Attack blocked with 401
```

---

## 📝 Alert Object Generated

```json
{
  "alert_id": "ALERT001",
  "token": "abc123-def456-ghi789",
  "user": "user1",
  "type": "Expired Token Usage",
  "description": "Request made with token expired at 2024-01-15T14:30:00",
  "endpoint": "/files/user1/read",
  "timestamp": "2024-01-15 14:45:00",
  "severity": "High"
}
```

---

## 🧪 Testing

### Automated Test Script
```bash
python test_rule8_token_expiry.py
```

> **Note:** The test manually sets `expires_at` to the past to simulate
> expiry without waiting 30 minutes.

### Manual Test — Wait for Natural Expiry

```bash
# Step 1: Login
curl -X POST http://localhost:5000/login ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"user1\",\"password\":\"user123\"}"

# Step 2: Use token normally (works fine)
curl -X GET http://localhost:5000/files/user1/read ^
  -H "Authorization: YOUR_TOKEN"

# Step 3: Wait 30 minutes...

# Step 4: Try again with same token (should get 401 + alert)
curl -X GET http://localhost:5000/files/user1/read ^
  -H "Authorization: YOUR_TOKEN"
```

**Expected response after expiry:**
```json
{"error": "Token expired"}
```
HTTP Status: `401 Unauthorized`

---

## ⚙️ Configuration

### Change expiry duration in `token_manager.py`:

```python
TOKEN_EXPIRY_MINUTES = 30   # change this value

# Examples:
TOKEN_EXPIRY_MINUTES = 5    # 5 minutes  (high security)
TOKEN_EXPIRY_MINUTES = 60   # 1 hour     (standard)
TOKEN_EXPIRY_MINUTES = 1440 # 24 hours   (long-lived)
```

---

## 🔧 Troubleshooting

### Problem: Always getting 401 immediately
The token store (`active_tokens`) is in-memory. If the web app
restarts, all tokens are lost — any existing token becomes invalid.
Login again to get a fresh token.

### Problem: Test script alert not appearing
The test script manipulates `token_manager.active_tokens` directly.
This only works if the test runs in the **same Python process** as the
web app. For a standalone server, wait for natural expiry or reduce
`TOKEN_EXPIRY_MINUTES` to `1` for quick testing.

---

## ✅ Success Checklist

- [ ] Token has `expires_at` field in login response
- [ ] Valid token requests return 200
- [ ] Expired token requests return 401
- [ ] Alert type is "Expired Token Usage"
- [ ] Alert severity is "High"
- [ ] Alert description includes the expiry timestamp
- [ ] Dashboard shows the alert

---

## 📋 Summary

| Property    | Details |
|-------------|---------|
| Rule Number | Rule 8 |
| Rule Name   | Token Usage After Expiry |
| Trigger     | Request with token past `expires_at` |
| Severity    | 🔴 High |
| Alert Type  | Expired Token Usage |
| Token TTL   | 30 minutes (configurable) |
| Test Script | `test_rule8_token_expiry.py` |
| Real-World  | Replay attacks, stolen token reuse |

---

**Rule 8 ensures stolen tokens have a limited attack window!** 🔴🛡️
