# Rule Comparison: All 8 Detection Rules

This document explains the eight security detection rules in the project and highlights how they differ.

---

## 📊 Rule Summary Table

| Rule | Name | Trigger | Alert Type | Severity | Primary Focus |
|------|------|---------|------------|----------|---------------|
| 1 | Multiple IP Usage | Same token used from >1 IP | Multiple IP Usage | 🔴 High | Token misuse / stolen token |
| 2 | High Request Frequency | Same token makes >20 requests | API Abuse | 🟠 Medium | Bot/abuse volume |
| 3 | Scope Violation | Non-admin accesses `admin` endpoint | Scope Violation | 🔴 High | Permission boundary |
| 4 | Unauthorized File Access | Token accesses another user's `/files/` path | Unauthorized Resource Access | 🔴 High | Horizontal authorization |
| 5 | Suspicious Device Usage | Same token changes User-Agent to Python | Access Context Anomaly | 🟠 Medium | Device/User-Agent anomaly |
| 6 | Abnormal Endpoint Access | Non-admin accesses `/admin/` endpoint | Suspicious Endpoint Access | 🔴 High | Privilege escalation probe |
| 7 | Impossible Travel | Different IPs in short time | Impossible Travel | 🔴 High | Geo anomaly / impossible travel |
| 8 | Expired Token Usage | Token used after expiry | Expired Token Usage | 🔴 High | Stolen or replayed expired token |

---

## 🔍 Rule-by-Rule Explanation

### Rule 1: Multiple IP Usage
- Detects a single token used from more than one IP address.
- This usually signals a stolen token being reused from another location.
- Implemented by comparing all logged IPs for the same token.
- Example: `user1` token first used from `10.0.0.1`, then later from `52.21.11.4`.

### Rule 2: High Request Frequency
- Detects when one token issues more than 20 requests.
- This is a volume-based alert for abuse, scraping, or automated attack behavior.
- Simple request counting over the token's activity history triggers the alert.
- Example: A token makes 30 API calls in one session.

### Rule 3: Scope Violation
- Detects when a non-admin user hits any endpoint containing `admin`.
- This flags a permission violation: the user is trying to go outside their scope.
- It is broad because it checks `admin` anywhere in the endpoint path and does not depend on the exact `/admin/` structure.
- Example: `user1` requests `/admin/dashboard` or `/admin/delete-user`.

### Rule 4: Unauthorized File Access
- Detects when a user uses their token to access another user's files.
- It compares the username in the `/files/<username>/...` path with the authenticated user.
- If they differ and the user is not admin, the rule raises a high-severity alert.
- Example: `user1` token requests `/files/user2/read`.

### Rule 5: Suspicious Device Usage
- Detects when the same token is used from multiple different User-Agents and the current request contains `python`.
- This signals a likely device/User-Agent switch, often from a browser to an automated script.
- It is useful for catching stolen token reuse or scripted abuse.
- Example: one request with `Mozilla/5.0`, then a later request with `python-requests/2.31` using the same token.

### Rule 6: Abnormal Endpoint Access
- Detects when a non-admin user accesses any endpoint containing `/admin/`.
- This is a stricter admin-probe alert than Rule 3, focusing on the exact admin path segment.
- It is intended to flag privilege escalation attempts and admin endpoint reconnaissance.
- Example: `user1` token requests `/admin/dashboard`.

### Rule 7: Impossible Travel (Geo Anomaly)
- Detects the same token used from different IPs within a short time window.
- This is a simplified geo-anomaly rule that treats rapid IP changes as physically impossible travel.
- If the previous request IP differs and the time delta is under 60 seconds, it raises a high-severity alert.
- Example: same token used from `192.168.1.10` then `52.21.11.4` within one minute.

### Rule 8: Expired Token Usage
- Detects when a token is used after its `expires_at` timestamp.
- This catches replay attacks or stolen tokens being reused after expiration.
- Because the request is logged before the token is blocked, the expired usage can still be detected.
- Example: a request arrives with a token that expired at `2026-04-05T12:00:00`.

---

## 🔄 How the Rules Differ

### Token context rules vs request pattern rules
- **Rule 1** and **Rule 5** both examine token context changes.
  - Rule 1 looks at IP changes.
  - Rule 5 looks at User-Agent changes.
- **Rule 2** examines request volume for a single token.
  - It is not about identity or role, but about abusive behavior.

### Authorization boundary rules
- **Rule 3** and **Rule 6** both fire on admin endpoint requests by non-admins.
- The difference is:
  - Rule 3 checks for `admin` anywhere in the endpoint.
  - Rule 6 checks specifically for `/admin/`.
- Both are high severity and often occur together on the same request.

### Resource access rule
- **Rule 4** is specifically about file ownership and horizontal access control.
- It does not depend on admin role or request volume.
- It detects unauthorized access to another user's protected resource path.

---

## ⚖️ Practical Differentiation

| Rule Pair | Key Difference | Why it matters |
|-----------|----------------|----------------|
| Rule 1 vs Rule 5 | IP change vs User-Agent change | Together they show stolen token behavior from different dimensions |
| Rule 2 vs Rule 5 | High volume vs device switch | Rule 2 means abuse intensity; Rule 5 means context shift |
| Rule 3 vs Rule 6 | `admin` text vs `/admin/` path | Rule 6 is a tighter admin-probe signal; Rule 3 is a broader scope violation |
| Rule 3/6 vs Rule 4 | Admin endpoint vs user file resource | Admin endpoints are privilege-related; file access is horizontal authorization |

---

## ✅ Investigation Guidance

- If you see **Rule 1** or **Rule 5**, suspect a stolen token or script reuse.
- If you see **Rule 2**, suspect automated abuse or a scraper.
- If you see **Rule 3** or **Rule 6**, focus on permission and admin access violations.
- If you see **Rule 4**, focus on unauthorized file access and user boundary enforcement.

---

## 📌 Summary

- **Rule 1**: Different IPs for same token.
- **Rule 2**: Excessive requests from one token.
- **Rule 3**: Non-admin hits an admin-related endpoint.
- **Rule 4**: User accesses another user's files.
- **Rule 5**: Same token changes User-Agent to Python.
- **Rule 6**: Non-admin accesses exact `/admin/` path.
- **Rule 7**: Same token used from different IPs within a short time window.
- **Rule 8**: Token used after its expiration time.

This comparison gives a single view of all eight rules and makes it easier to distinguish their detection goals.
