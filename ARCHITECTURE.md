# System Architecture

## Overview

The OAuth Token Abuse Detection system is divided into two independent services that communicate through shared log files.

```
┌─────────────────────────────────────────────────────────────────┐
│                    OAUTH TOKEN ABUSE DETECTION                   │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────────────────┐    ┌──────────────────────────────┐
│   USER WEB APPLICATION       │    │  SECURITY DASHBOARD          │
│   (Port 5000)                │    │  (Port 5001)                 │
│                              │    │                              │
│  ┌────────────────────────┐  │    │  ┌────────────────────────┐ │
│  │  Authentication        │  │    │  │  Alert Visualization   │ │
│  │  - Login System        │  │    │  │  - Alert Table         │ │
│  │  - Token Generation    │  │    │  │  - Severity Highlighting│ │
│  └────────────────────────┘  │    │  └────────────────────────┘ │
│                              │    │                              │
│  ┌────────────────────────┐  │    │  ┌────────────────────────┐ │
│  │  Protected Endpoints   │  │    │  │  Activity Monitoring   │ │
│  │  - File Operations     │  │    │  │  - Request Logs        │ │
│  │  - Admin Operations    │  │    │  │  - User Activity       │ │
│  └────────────────────────┘  │    │  └────────────────────────┘ │
│                              │    │                              │
│  ┌────────────────────────┐  │    │  ┌────────────────────────┐ │
│  │  Monitoring System     │  │    │  │  Statistics Panel      │ │
│  │  - Activity Logging    │  │    │  │  - Total Tokens        │ │
│  │  - IP Tracking         │  │    │  │  - Total Requests      │ │
│  │  - User-Agent Tracking │  │    │  │  - Alert Count         │ │
│  └────────────────────────┘  │    │  └────────────────────────┘ │
│                              │    │                              │
│  ┌────────────────────────┐  │    │  ┌────────────────────────┐ │
│  │  Detection Engine      │  │    │  │  Auto-Refresh          │ │
│  │  - 8 Detection Rules   │  │    │  │  - 5 Second Interval   │ │
│  │  - Alert Generation    │  │    │  │  - Real-time Updates   │ │
│  └────────────────────────┘  │    │  └────────────────────────┘ │
│                              │    │                              │
└──────────────┬───────────────┘    └───────────────┬──────────────┘
               │                                    │
               │         WRITES                     │  READS
               ▼                                    ▼
        ┌──────────────────────────────────────────────┐
        │           SHARED LOG FILES                   │
        │                                              │
        │  ┌────────────────────────────────────────┐ │
        │  │  logs/token_activity.json              │ │
        │  │  - Token usage logs                    │ │
        │  │  - IP addresses                        │ │
        │  │  - User-agents                         │ │
        │  │  - Endpoints accessed                  │ │
        │  │  - Timestamps                          │ │
        │  └────────────────────────────────────────┘ │
        │                                              │
        │  ┌────────────────────────────────────────┐ │
        │  │  logs/alerts.json                      │ │
        │  │  - Security alerts                     │ │
        │  │  - Alert types                         │ │
        │  │  - Severity levels                     │ │
        │  │  - Affected users                      │ │
        │  └────────────────────────────────────────┘ │
        └──────────────────────────────────────────────┘
```

## Service Responsibilities

### User Web Application (Port 5000)

**Purpose:** Handle normal user operations and security monitoring

**Components:**
- `auth.py` - User authentication
- `token_manager.py` - Token generation and validation
- `middleware.py` - Token validation middleware
- `monitor.py` - Activity logging
- `detection_engine.py` - Abuse detection rules
- `file_manager.py` - File access control

**Endpoints:**
- `POST /login` - User authentication
- `GET /files/<user>/read` - Read files
- `POST /files/<user>/write` - Write files
- `PUT /files/<user>/modify` - Modify files
- `DELETE /files/<user>/delete` - Delete files
- `GET /admin/dashboard` - Admin dashboard
- `DELETE /admin/delete-user` - Delete user
- `GET /admin/all-files` - Access all files

**Data Flow:**
1. User authenticates → Token generated
2. User makes API request → Token validated
3. Request logged → Activity stored
4. Detection engine analyzes → Alerts generated
5. Logs written to shared files

### Security Dashboard (Port 5001)

**Purpose:** Provide security monitoring interface for analysts

**Components:**
- `dashboard_app.py` - Dashboard Flask application

**Endpoints:**
- `GET /dashboard` - Main dashboard page
- `GET /api/alerts` - Fetch security alerts
- `GET /api/activity` - Fetch token activity
- `GET /api/statistics` - Fetch system statistics

**Data Flow:**
1. Dashboard loads → Fetches data from APIs
2. APIs read shared log files
3. Data displayed in tables and panels
4. Auto-refresh every 5 seconds

## Communication Pattern

```
User Request → Web App → Monitoring → Detection → Logs
                                                    ↓
Dashboard ← API Endpoints ← Read ← Shared Log Files
```

## Detection Rules

1. **Multiple IP Usage** - Token used from different IP addresses
2. **High Request Frequency** - More than 20 requests from same token
3. **Scope Violation** - Accessing admin endpoints without permission
4. **Unauthorized File Access** - Accessing other users' files
5. **Suspicious Device Usage** - User-agent changes (e.g., to automated scripts)
6. **Abnormal Endpoint Access** - Unusual privilege escalation attempts

## Security Features

- **Role-Based Access Control (RBAC)**
  - Admin: read, write, delete, admin
  - User: read, write

- **Token Validation**
  - Every protected endpoint requires valid token
  - Token contains user, role, scope, timestamp

- **Activity Monitoring**
  - All requests logged with metadata
  - IP address tracking
  - User-agent tracking
  - Timestamp recording

- **Real-Time Detection**
  - Analysis runs on every request
  - Immediate alert generation
  - Severity classification (High, Medium, Low)

## Deployment

### Development Mode

Run both services separately:

```bash
# Terminal 1
cd web_app
python app.py

# Terminal 2
cd dashboard
python dashboard_app.py
```

### Production Considerations

For production deployment:

1. Use production WSGI server (e.g., Gunicorn)
2. Replace file-based logs with database
3. Add authentication for dashboard
4. Implement HTTPS
5. Add rate limiting
6. Use message queue for async processing
7. Add log rotation
8. Implement backup strategy

## Testing

Use the provided test script:

```bash
python test_abuse_scenarios.py
```

This will:
- Test normal user behavior
- Trigger scope violations
- Attempt unauthorized access
- Generate high-frequency requests
- Display results on dashboard

## Monitoring Best Practices

1. **Regular Dashboard Checks**
   - Monitor alert panel for high-severity alerts
   - Review activity patterns
   - Check for unusual IP addresses

2. **Alert Response**
   - Investigate high-severity alerts immediately
   - Review user activity history
   - Consider token revocation if abuse confirmed

3. **Log Management**
   - Regularly archive old logs
   - Monitor log file sizes
   - Implement log rotation

4. **Performance**
   - Monitor response times
   - Check detection engine performance
   - Optimize rules if needed
