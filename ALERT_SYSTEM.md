# Alert System Documentation

## Overview

The OAuth Token Abuse Detection system includes a **real-time alert generation and visualization system** that detects suspicious token behavior and displays alerts dynamically in the security dashboard.

## Alert Generation Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                    ALERT WORKFLOW                           │
└─────────────────────────────────────────────────────────────┘

1. USER MAKES API REQUEST
   ↓
   Example: GET /admin/delete-user
   Headers: Authorization: abc123

2. MIDDLEWARE INTERCEPTS REQUEST
   ↓
   File: web_app/middleware.py
   - Validates token
   - Extracts metadata (IP, user-agent, endpoint)

3. ACTIVITY LOGGED
   ↓
   File: web_app/monitor.py
   - Logs to: logs/token_activity.json
   - Records: token, user, endpoint, IP, timestamp

4. DETECTION ENGINE ANALYZES
   ↓
   File: web_app/detection_engine.py
   - Runs 8 detection rules
   - Checks for suspicious patterns

5. ALERT GENERATED (if suspicious)
   ↓
   Function: generate_alert()
   - Creates alert object
   - Assigns unique alert_id
   - Sets severity level

6. ALERT STORED
   ↓
   File: logs/alerts.json
   - Appends to JSON array
   - Preserves all previous alerts

7. DASHBOARD FETCHES ALERTS
   ↓
   API: GET /api/alerts
   - Dashboard polls every 5 seconds
   - Retrieves all alerts

8. ALERTS DISPLAYED
   ↓
   Dashboard: http://localhost:5001/dashboard
   - Shows in Alert Monitoring Table
   - Color-coded by severity
   - Auto-updates without page refresh
```

## Alert Object Structure

Each alert contains the following fields:

```json
{
  "alert_id": "ALERT001",
  "token": "abc123-def456-ghi789",
  "user": "user1",
  "type": "Scope Violation",
  "description": "User attempted admin endpoint without permission",
  "endpoint": "/admin/delete-user",
  "severity": "High",
  "timestamp": "2026-03-11 14:22:10"
}
```

### Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| alert_id | string | Unique identifier (ALERT001, ALERT002, ...) |
| token | string | Token that triggered the alert |
| user | string | Username associated with the token |
| type | string | Type of suspicious behavior detected |
| description | string | Detailed description of the alert |
| endpoint | string | API endpoint that was accessed |
| severity | string | Alert severity (High, Medium, Low) |
| timestamp | string | When the alert was generated |

## Detection Rules

The system implements 8 detection rules that trigger alerts:

### Rule 1: Multiple IP Usage
**Trigger**: Same token used from different IP addresses
**Severity**: High
**Example**:
```
Token abc123 used from:
- 192.168.1.10
- 45.77.21.90
→ Alert: "Token used from 2 different IP addresses"
```

### Rule 2: High Request Frequency
**Trigger**: More than 20 requests from same token
**Severity**: Medium
**Example**:
```
Token abc123 made 25 requests in short time
→ Alert: "Excessive requests detected: 25 requests"
```

### Rule 3: Scope Violation
**Trigger**: Token accesses endpoint outside its scope
**Severity**: High
**Example**:
```
User token (scope: read, write) tries:
DELETE /admin/delete-user
→ Alert: "User attempted admin endpoint without permission"
```

### Rule 4: Unauthorized File Access
**Trigger**: User tries to access another user's files
**Severity**: High
**Example**:
```
user1 token tries to access:
GET /files/user2/read
→ Alert: "User attempted to access user2's files"
```

### Rule 5: Suspicious Device Usage
**Trigger**: User-agent changes (e.g., browser to script)
**Severity**: Medium
**Example**:
```
Previous: Mozilla/5.0 Chrome
Current: python-requests/2.31
→ Alert: "Suspicious device change detected (automated script)"
```

### Rule 6: Abnormal Endpoint Access
**Trigger**: Regular user accesses admin endpoints
**Severity**: High
**Example**:
```
User role tries:
GET /admin/dashboard
→ Alert: "Unusual high-privilege endpoint access attempt"
```

## Alert Storage

### File Location
```
logs/alerts.json
```

### File Format
```json
[
  {
    "alert_id": "ALERT001",
    "token": "abc123",
    "user": "user1",
    "type": "Scope Violation",
    "endpoint": "/admin/delete-user",
    "severity": "High",
    "timestamp": "2026-03-11 14:22:10"
  },
  {
    "alert_id": "ALERT002",
    "token": "xyz456",
    "user": "user2",
    "type": "Multiple IP Usage",
    "endpoint": "/files/user2/read",
    "severity": "Medium",
    "timestamp": "2026-03-11 14:25:33"
  }
]
```

### Storage Behavior
- Alerts are **appended** to the array
- Previous alerts are **never deleted**
- File is created automatically if it doesn't exist
- JSON format with 2-space indentation

## Dashboard Display

### Alert Monitoring Table

The dashboard displays alerts in a table with the following columns:

| Alert ID | User  | Type              | Endpoint           | Severity | Timestamp |
|----------|-------|-------------------|--------------------|----------|-----------|
| ALERT001 | user1 | Scope Violation   | /admin/delete-user | High     | 14:22:10  |
| ALERT002 | user2 | Multiple IP Usage | /files/user2/read  | Medium   | 14:25:33  |

### Severity Color Coding

Alerts are color-coded based on severity:

- 🔴 **High** (Red) - Critical security violations
  - Scope violations
  - Unauthorized access
  - Privilege escalation attempts

- 🟠 **Medium** (Orange) - Suspicious behavior
  - API abuse
  - Device changes
  - High request frequency

- 🟡 **Low** (Yellow) - Minor anomalies
  - Unusual patterns
  - Edge cases

### CSS Classes
```css
.severity-High {
    color: red;
    font-weight: bold;
}

.severity-Medium {
    color: orange;
    font-weight: bold;
}

.severity-Low {
    color: #f0ad4e;
}
```

## API Endpoints

### GET /api/alerts

Returns all alerts from logs/alerts.json

**Request:**
```bash
curl http://localhost:5001/api/alerts
```

**Response:**
```json
[
  {
    "alert_id": "ALERT001",
    "token": "abc123",
    "user": "user1",
    "type": "Scope Violation",
    "endpoint": "/admin/delete-user",
    "severity": "High",
    "timestamp": "2026-03-11 14:22:10"
  }
]
```

### GET /api/statistics

Returns system statistics including alert count

**Request:**
```bash
curl http://localhost:5001/api/statistics
```

**Response:**
```json
{
  "total_tokens": 3,
  "total_requests": 45,
  "suspicious_alerts": 5,
  "active_tokens": 3
}
```

## Dynamic Updates

### Auto-Refresh Mechanism

The dashboard automatically updates every 5 seconds using JavaScript:

```javascript
function updateDashboard() {
    updateStatistics();
    updateAlerts();
    updateActivity();
}

// Initial load
updateDashboard();

// Auto-refresh every 5 seconds
setInterval(updateDashboard, 5000);
```

### Update Process

1. **JavaScript fetches data** from API endpoints
2. **Parses JSON response**
3. **Updates DOM elements** dynamically
4. **No page reload required**
5. **Repeats every 5 seconds**

## Testing the Alert System

### Method 1: Automated Demo
```bash
python demo_alert_system.py
```

This will:
- Generate various types of alerts
- Show alerts being created
- Display alerts on dashboard
- Provide verification steps

### Method 2: Manual Testing

**Step 1: Start Services**
```bash
# Terminal 1
cd web_app
python app.py

# Terminal 2
cd dashboard
python dashboard_app.py
```

**Step 2: Login and Get Token**
```bash
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"user1","password":"user123"}'
```

**Step 3: Trigger Alert**
```bash
# Scope violation
curl -X DELETE http://localhost:5000/admin/delete-user \
  -H "Authorization: YOUR_TOKEN"
```

**Step 4: View Dashboard**
Open http://localhost:5001/dashboard and watch the alert appear

### Method 3: Test Suite
```bash
python test_abuse_scenarios.py
```

## Verification Checklist

✅ **Alert Generation**
- [ ] Alerts created when suspicious behavior detected
- [ ] Each alert has unique alert_id
- [ ] Alerts include all required fields
- [ ] Severity levels assigned correctly

✅ **Alert Storage**
- [ ] Alerts saved to logs/alerts.json
- [ ] File format is valid JSON
- [ ] Previous alerts preserved
- [ ] File created if doesn't exist

✅ **API Endpoints**
- [ ] GET /api/alerts returns all alerts
- [ ] Response is valid JSON array
- [ ] Alerts sorted by timestamp
- [ ] API accessible from dashboard

✅ **Dashboard Display**
- [ ] Alerts appear in table
- [ ] Color-coded by severity
- [ ] All columns populated
- [ ] Auto-refresh works (5 seconds)

✅ **Real-Time Updates**
- [ ] New alerts appear without refresh
- [ ] Statistics update automatically
- [ ] No page reload required
- [ ] JavaScript console shows no errors

## Troubleshooting

### Alerts Not Appearing

**Problem**: Alerts not showing on dashboard

**Solutions**:
1. Check if both services are running
2. Verify logs/alerts.json exists and has data
3. Check browser console for JavaScript errors
4. Verify API endpoint: http://localhost:5001/api/alerts
5. Clear browser cache

### Alerts Not Generated

**Problem**: No alerts created despite suspicious activity

**Solutions**:
1. Verify detection engine is running
2. Check middleware is calling analyze_activity()
3. Ensure logs directory exists
4. Check file permissions
5. Review detection_engine.py for errors

### Dashboard Not Updating

**Problem**: Dashboard doesn't auto-refresh

**Solutions**:
1. Check browser console for errors
2. Verify dashboard.js is loaded
3. Check network tab for API calls
4. Ensure setInterval is running
5. Try hard refresh (Ctrl+F5)

## Code References

### Alert Generation
**File**: `web_app/detection_engine.py`
**Function**: `generate_alert()`

### Alert Analysis
**File**: `web_app/detection_engine.py`
**Function**: `analyze_activity()`

### Alert API
**File**: `dashboard/dashboard_app.py`
**Route**: `@app.route('/api/alerts')`

### Dashboard Display
**File**: `templates/dashboard.html`
**Element**: `<tbody id="alerts-body">`

### Auto-Refresh
**File**: `static/dashboard.js`
**Function**: `updateAlerts()`

## Summary

The alert system provides:
- ✅ Real-time detection of suspicious behavior
- ✅ Automatic alert generation with unique IDs
- ✅ Persistent storage in JSON format
- ✅ RESTful API for alert retrieval
- ✅ Dynamic dashboard visualization
- ✅ Color-coded severity levels
- ✅ Auto-refresh every 5 seconds
- ✅ Complete audit trail

The system is **fully functional and connected** across all components!
