# Rule 7: Impossible Travel (Geo Anomaly) Detection

## 📋 Overview

**Rule 7** detects when the same token is used from two **different IP
addresses within less than 60 seconds**. Since it is physically impossible
to travel between two distant locations that quickly, this strongly
indicates the token has been **stolen and used simultaneously** by an
attacker.

---

## 🎯 Detection Criteria

| Property | Value |
|----------|-------|
| **Rule Name** | Impossible Travel |
| **Alert Type** | Impossible Travel |
| **Trigger Condition** | Same token, different IPs, time gap < 60 seconds |
| **Severity Level** | 🔴 High |
| **Detection Method** | Timestamp + IP comparison between consecutive requests |

---

## 💡 How It Works

### Detection Code (from `detection_engine.py`):

```python
# Rule 7: Impossible Travel
if len(token_logs) >= 2:
    sorted_logs = sorted(token_logs, key=lambda x: x["timestamp"])
    prev = sorted_logs[-2]
    curr = sorted_logs[-1]
    if prev["ip"] != curr["ip"]:
        t_prev   = datetime.strptime(prev["timestamp"], "%Y-%m-%d %H:%M:%S")
        t_curr   = datetime.strptime(curr["timestamp"], "%Y-%m-%d %H:%M:%S")
        diff_sec = (t_curr - t_prev).total_seconds()
        if 0 < diff_sec < 60:
            generate_alert(token, user, "Impossible Travel",
                           f"Token used from {prev['ip']} then {curr['ip']} "
                           f"within {int(diff_sec)}s",
                           endpoint, "High")
```

### Logic in Simple Words:

```
Look at the last 2 requests for this token
IF the IPs are different
AND the time between them is less than 60 seconds
THEN → Generate Impossible Travel Alert!
```

### Detection Flow:

```
New request arrives
        ↓
Get all previous requests for this token
        ↓
Compare last 2 requests
        ↓
Different IPs?
        ↓
   YES ─────────────────────────────────┐
        ↓                               │
   NO → No alert                        ↓
                            Time gap < 60 seconds?
                                        ↓
                            YES → 🚨 Generate Alert!
                                        ↓
                            NO  → No alert (could be VPN switch)
```

---

## 📊 Scenarios

### Scenario 1: Rapid IP switch (token stolen) ❌
```
Request 1:  token=abc  IP: 192.168.1.10  time: 14:30:00
Request 2:  token=abc  IP: 45.77.21.90   time: 14:30:05

IP changed:    YES
Time gap:      5 seconds → less than 60

Result: 🚨 ALERT - Impossible Travel (High)
        "Token used from 192.168.1.10 then 45.77.21.90 within 5s"
```

### Scenario 2: Same IP, multiple requests ✅
```
Request 1:  token=abc  IP: 192.168.1.10  time: 14:30:00
Request 2:  token=abc  IP: 192.168.1.10  time: 14:30:05

IP changed:    NO

Result: ✅ NO ALERT
```

### Scenario 3: Different IPs but slow (VPN switch) ✅
```
Request 1:  token=abc  IP: 192.168.1.10  time: 14:30:00
Request 2:  token=abc  IP: 45.77.21.90   time: 14:35:00

IP changed:    YES
Time gap:      300 seconds → more than 60

Result: ✅ NO ALERT (could be legitimate VPN change)
```

---

## 📝 Alert Object Generated

```json
{
  "alert_id": "ALERT001",
  "token": "abc123-def456-ghi789",
  "user": "user1",
  "type": "Impossible Travel",
  "description": "Token used from 192.168.1.10 then 45.77.21.90 within 5s",
  "endpoint": "/files/user1/read",
  "timestamp": "2024-01-15 14:30:05",
  "severity": "High"
}
```

---

## 🧪 Testing

### Automated Test Script
```bash
python test_rule7_impossible_travel.py
```

### Manual curl Test

#### Step 1: Login
```bash
curl -X POST http://localhost:5000/login ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"user1\",\"password\":\"user123\"}"
```

#### Step 2: Request from Location A
```bash
curl -X GET http://localhost:5000/files/user1/read ^
  -H "Authorization: YOUR_TOKEN" ^
  -H "X-Forwarded-For: 192.168.1.10"
```

#### Step 3: Immediately request from Location B
```bash
curl -X GET http://localhost:5000/files/user1/read ^
  -H "Authorization: YOUR_TOKEN" ^
  -H "X-Forwarded-For: 45.77.21.90"
```

#### Step 4: Check alerts
```bash
curl http://localhost:5001/api/alerts
```

---

## Rule 7 vs Rule 1 — Key Difference

| | Rule 1 | Rule 7 |
|---|---|---|
| Alert Type | Multiple IP Usage | Impossible Travel |
| Trigger | Any 2+ IPs ever | 2 different IPs within 60s |
| Focus | Token shared across locations | Physically impossible movement |
| Severity | 🔴 High | 🔴 High |
| Time-aware | No | Yes |

**Rule 1** fires whenever a token is seen from more than one IP — even
if the switch happened hours apart (e.g. user changed networks).

**Rule 7** only fires when the switch happens within 60 seconds —
making it a much stronger signal of active token theft.

---

## 🌍 Real-World Comparison

```
Real-world: User logs in from Mumbai at 10:00:00
            Same token used from New York at 10:00:30
            → Physically impossible → Token stolen

This system: IP 192.168.1.10 at 14:30:00
             IP 45.77.21.90  at 14:30:05 (5 seconds later)
             → Impossible Travel alert fired
```

This is the same detection used by:
- **Google** — "New sign-in from unusual location"
- **AWS** — GuardDuty `UnauthorizedAccess:IAMUser/TorIPCaller`
- **Banks** — Fraud detection on card usage from two countries

---

## ⚙️ Configuration

### Change the time threshold:
```python
# In detection_engine.py — change 60 to any value in seconds
if 0 < diff_sec < 60:   # currently 60 seconds
```

### Stricter (30 seconds):
```python
if 0 < diff_sec < 30:
```

### More lenient (5 minutes):
```python
if 0 < diff_sec < 300:
```

---

## ✅ Success Checklist

- [ ] Logged in as user1
- [ ] Made request from IP A
- [ ] Immediately made request from IP B (same token)
- [ ] Alert type is "Impossible Travel"
- [ ] Alert description shows both IPs and time gap
- [ ] Alert severity is "High"
- [ ] Same-IP requests produced no alert

---

## 📋 Summary

| Property    | Details |
|-------------|---------|
| Rule Number | Rule 7 |
| Rule Name   | Impossible Travel |
| Trigger     | Different IPs within 60 seconds, same token |
| Severity    | 🔴 High |
| Alert Type  | Impossible Travel |
| Test Script | `test_rule7_impossible_travel.py` |
| Real-World  | Token theft, simultaneous session hijacking |

---

**Rule 7 catches active token theft in real time!** 🔴🛡️
