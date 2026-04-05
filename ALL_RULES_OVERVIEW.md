# All 8 Detection Rules — Complete Guide

## Quick Reference Table

| Rule | Name | Alert Type | Severity | What It Watches |
|------|------|-----------|----------|-----------------|
| 1 | Multiple IP Usage | Multiple IP Usage | 🔴 High | IP address per token |
| 2 | High Request Frequency | API Abuse | 🟠 Medium | Request count per token |
| 3 | Scope Violation | Scope Violation | 🔴 High | Role vs endpoint permission |
| 4 | Unauthorized File Access | Unauthorized Resource Access | 🔴 High | File ownership vs requester |
| 5 | Suspicious Device Usage | Access Context Anomaly | 🟠 Medium | User-Agent per token |
| 6 | Abnormal Endpoint Access | Suspicious Endpoint Access | 🔴 High | Endpoint path vs role |

---

## Rule 1 — Multiple IP Usage

### What it detects
A single token being used from more than one IP address.

### Detection code
```python
ips = set([log["ip"] for log in token_logs])
if len(ips) > 1:
    generate_alert(..., "Multiple IP Usage", ..., "High")
```

### Trigger condition
```
Same token → 2 or more different IP addresses
```

### Example
```
Request 1:  token=abc  IP: 127.0.0.1       ← normal
Request 2:  token=abc  IP: 203.0.113.45    ← different IP → 🚨 ALERT
```

### What it means in real life
The token was likely **stolen**. A legitimate user stays on one network.
If the same token appears from two different IPs, an attacker may have
intercepted it and is using it from their own machine.

### Severity: 🔴 High
Token theft is a critical security event.

---

## Rule 2 — High Request Frequency

### What it detects
A single token making more than 20 API requests — indicating automated abuse.

### Detection code
```python
if len(token_logs) > 20:
    generate_alert(..., "API Abuse", ..., "Medium")
```

### Trigger condition
```
Same token → more than 20 total requests
```

### Example
```
Requests 1–20:   token=abc  GET /files/user1/read   ← normal
Request 21:      token=abc  GET /files/user1/read   ← 🚨 ALERT
Request 22–25:   token=abc  GET /files/user1/read   ← more alerts
```

### What it means in real life
A bot, scraper, or denial-of-service attack is hammering the API.
Normal human users don't make 20+ requests in a short period.

### Severity: 🟠 Medium
Abuse but not necessarily a breach — could be a buggy app or scraper.

---

## Rule 3 — Scope Violation

### What it detects
A non-admin user accessing any endpoint that contains the word `admin`.

### Detection code
```python
if "admin" in endpoint and log_entry["role"] != "admin":
    generate_alert(..., "Scope Violation", ..., "High")
```

### Trigger condition
```
Endpoint contains "admin"  AND  user role != "admin"
```

### Example
```
user1 (role: user) → GET /admin/dashboard   → 🚨 ALERT
user1 (role: user) → DELETE /admin/delete-user → 🚨 ALERT
admin (role: admin) → GET /admin/dashboard  → ✅ No alert
```

### What it means in real life
The user is going **outside their assigned permission scope**.
This is a classic privilege escalation attempt — trying to access
resources their role was never meant to reach.

### Severity: 🔴 High
Direct permission boundary violation.

---

## Rule 4 — Unauthorized File Access

### What it detects
A user accessing another user's files — cross-user file access.

### Detection code
```python
if "/files/" in endpoint:
    path_parts = endpoint.split("/")
    accessed_user = path_parts[2]
    if accessed_user != user and log_entry["role"] != "admin":
        generate_alert(..., "Unauthorized Resource Access", ..., "High")
```

### Trigger condition
```
Endpoint is /files/<target>/...
AND target user != logged-in user
AND role != admin
```

### Example
```
user1 → GET /files/user1/read   → ✅ No alert (own files)
user1 → GET /files/user2/read   → 🚨 ALERT (user2's files)
user1 → POST /files/user2/write → 🚨 ALERT
admin → GET /files/user2/read   → ✅ No alert (admin allowed)
```

### What it means in real life
A user is trying to read or write another user's private data.
This is a **horizontal privilege escalation** — same role level,
but accessing data that belongs to someone else.

### Severity: 🔴 High
Direct data privacy violation.

---

## Rule 5 — Suspicious Device Usage

### What it detects
A token being used from multiple different devices/tools, specifically
when the current request comes from a Python script after being used
from a different User-Agent.

### Detection code
```python
user_agents = set([log["user_agent"] for log in token_logs])
if len(user_agents) > 1 and "python" in user_agent.lower():
    generate_alert(..., "Access Context Anomaly", ..., "Medium")
```

### Trigger condition
```
Same token → 2+ unique User-Agents
AND current request User-Agent contains "python"
```

### Example
```
Request 1:  token=abc  User-Agent: Mozilla/5.0          ← browser
Request 2:  token=abc  User-Agent: python-requests/2.31 ← 🚨 ALERT
```

### What it means in real life
The token was used in a browser first, then picked up by an automated
script. This suggests the token was **stolen** and handed to an attacker's
tool, or the user is running unauthorized automation.

### Severity: 🟠 Medium
Suspicious but could be a legitimate developer switching tools.

---

## Rule 6 — Abnormal Endpoint Access

### What it detects
A non-admin user accessing endpoints under the `/admin/` path —
flagging it specifically as a **privilege escalation pattern**.

### Detection code
```python
if "/admin/" in endpoint and log_entry["role"] != "admin":
    generate_alert(..., "Suspicious Endpoint Access", ..., "High")
```

### Trigger condition
```
Endpoint contains "/admin/"  AND  user role != "admin"
```

### Example
```
user1 → GET /admin/dashboard      → 🚨 ALERT
user1 → DELETE /admin/delete-user → 🚨 ALERT
admin → GET /admin/dashboard      → ✅ No alert
```

### What it means in real life
The user is not just crossing a permission boundary (Rule 3) —
they are specifically **probing admin infrastructure**. This is
the pattern of an attacker doing reconnaissance on what admin
endpoints exist and what they can do.

### Severity: 🔴 High
Privilege escalation attempt.

---

## How All 6 Rules Differ

### By what they monitor

```
Rule 1 → monitors:  IP address
Rule 2 → monitors:  request count
Rule 3 → monitors:  endpoint name vs role
Rule 4 → monitors:  file path ownership
Rule 5 → monitors:  User-Agent / device
Rule 6 → monitors:  endpoint path vs role
```

### By threat category

```
Token Theft:          Rule 1 (different IP),  Rule 5 (different device)
Abuse / DoS:          Rule 2 (too many requests)
Privilege Escalation: Rule 3 (scope),         Rule 6 (admin path probing)
Data Privacy:         Rule 4 (cross-user files)
```

### By severity

```
🔴 High   → Rule 1, Rule 3, Rule 4, Rule 6
🟠 Medium → Rule 2, Rule 5
```

### By when they fire (single request vs history)

```
Needs request history:   Rule 1, Rule 2, Rule 5
Single request enough:   Rule 3, Rule 4, Rule 6
```

Rule 1, 2, and 5 need to look back at **previous requests** for the
same token to detect the pattern. Rule 3, 4, and 6 can fire on the
**very first request** if the conditions are met.

---

## Rule 3 vs Rule 6 — The Closest Pair

These two are the most similar and always fire together:

| | Rule 3 | Rule 6 |
|---|---|---|
| Alert Type | Scope Violation | Suspicious Endpoint Access |
| Checks for | `"admin" in endpoint` | `"/admin/" in endpoint` |
| Focus | Permission boundary crossed | Privilege escalation intent |
| Edge case | Fires on `/adminpanel` | Does NOT fire on `/adminpanel` |

**Rule 3** = "You don't have permission for this"
**Rule 6** = "You shouldn't even be knocking on that door"

They fire as a **pair** on every `/admin/` access by a non-admin,
giving analysts two separate signals — which mirrors how real SIEM
systems like Splunk and AWS Security Hub work.

---

## Rule 1 vs Rule 5 — Both Detect Token Theft

Both rules detect that a token is being used in an unexpected context,
but they look at different signals:

| | Rule 1 | Rule 5 |
|---|---|---|
| Signal | IP address change | User-Agent change |
| Severity | 🔴 High | 🟠 Medium |
| Threshold | Any 2nd IP | 2+ agents AND current is Python |
| Fires on | First different IP | Only when Python agent detected |

**Rule 1** is stricter — any IP change triggers it immediately.
**Rule 5** is more lenient — only triggers when a Python script
is involved, reducing false positives from users switching browsers.

---

## Rule 3 vs Rule 4 — Both Detect Unauthorized Access

Both rules catch users accessing things they shouldn't, but at
different levels:

| | Rule 3 | Rule 4 |
|---|---|---|
| Resource type | Admin endpoints | User files |
| Attack type | Vertical escalation (user → admin) | Horizontal escalation (user → user) |
| Who it protects | Admin functions | User data privacy |
| Admin exempt? | No (admin can access) | Yes (admin can access all files) |

**Rule 3** = trying to go **up** (user trying to be admin)
**Rule 4** = trying to go **sideways** (user1 trying to be user2)

---

## Attack Scenarios and Which Rules Fire

### Scenario A: Stolen token used from attacker's machine
```
Original user: 192.168.1.1  Mozilla/5.0
Attacker:      45.77.21.90  python-requests

Rule 1 fires → different IP
Rule 5 fires → different User-Agent (python)
```

### Scenario B: Bot scraping the API
```
Same token, same IP, 25 rapid requests

Rule 2 fires → >20 requests
```

### Scenario C: Regular user trying admin access
```
user1 → GET /admin/dashboard

Rule 3 fires → "admin" in endpoint, role != admin
Rule 6 fires → "/admin/" in endpoint, role != admin
```

### Scenario D: user1 reading user2's files
```
user1 → GET /files/user2/read

Rule 4 fires → accessed_user (user2) != logged_in_user (user1)
```

### Scenario E: Full attack chain (worst case)
```
Attacker steals token, uses from new IP with Python script,
then tries to access admin endpoints and other users' files

Rule 1 fires → new IP
Rule 5 fires → Python User-Agent
Rule 3 fires → admin endpoint
Rule 6 fires → /admin/ path
Rule 4 fires → other user's files
```

---

## Test Scripts

| Rule | Test Script |
|------|------------|
| Rule 1 | `python test_rule1_multiple_ip.py` |
| Rule 2 | `python test_rule2_high_frequency.py` |
| Rule 3 | `python test_rule3_scope_violation.py` |
| Rule 4 | `python test_rule4_unauthorized_access.py` |
| Rule 5 | `python test_rule5_suspicious_device.py` |
| Rule 6 | `python test_rule6_abnormal_endpoint.py` |
| All    | `python test_abuse_scenarios.py` |

---

## Documentation Files

| Rule | Documentation |
|------|--------------|
| Rule 2 | `RULE2_DOCUMENTATION.md` |
| Rule 3 | `RULE3_DOCUMENTATION.md` |
| Rule 4 | `RULE4_DOCUMENTATION.md` |
| Rule 5 | `RULE5_DOCUMENTATION.md` |
| Rule 6 | `RULE6_DOCUMENTATION.md` |
| All    | `ALL_RULES_OVERVIEW.md` ← this file |
