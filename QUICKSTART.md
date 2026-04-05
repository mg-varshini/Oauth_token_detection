# Quick Start Guide

## Installation

1. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

## Running the System

### Method 1: Manual Start (Recommended for Development)

**Step 1: Start User Web Application**

Open a terminal and run:
```bash
cd web_app
python app.py
```

You should see:
```
============================================================
USER WEB APPLICATION SERVER
============================================================
Running on: http://localhost:5000
Users can login and access protected resources
============================================================
```

**Step 2: Start Security Dashboard**

Open a second terminal and run:
```bash
cd dashboard
python dashboard_app.py
```

You should see:
```
============================================================
SECURITY MONITORING DASHBOARD
============================================================
Running on: http://localhost:5001
Security analysts can monitor token abuse detection
============================================================
```

### Method 2: Automated Start

Run both services with one command:
```bash
python start_services.py
```

## Testing the System

### 1. Login as a User

1. Open browser: http://localhost:5000
2. Login with test credentials:
   - **user1** / user123
   - **user2** / user234
   - **admin** / admin123
3. Copy the generated token

### 2. Make API Requests

Use curl or Postman to test endpoints:

**Normal Request:**
```bash
curl -X GET http://localhost:5000/files/user1/read \
  -H "Authorization: YOUR_TOKEN_HERE"
```

**Scope Violation (triggers alert):**
```bash
curl -X DELETE http://localhost:5000/admin/delete-user \
  -H "Authorization: USER1_TOKEN_HERE"
```

**Unauthorized Access (triggers alert):**
```bash
curl -X GET http://localhost:5000/files/user2/read \
  -H "Authorization: USER1_TOKEN_HERE"
```

### 3. View Security Dashboard

1. Open browser: http://localhost:5001/dashboard
2. Watch real-time updates of:
   - System statistics
   - Security alerts
   - Token activity

### 4. Run Automated Tests

Execute the test suite:
```bash
python test_abuse_scenarios.py
```

This will:
- Login as multiple users
- Perform normal operations
- Trigger various abuse scenarios
- Display results

## Understanding the Dashboard

### System Statistics Panel
- **Total Tokens:** Number of unique tokens issued
- **Total Requests:** All API requests made
- **Suspicious Alerts:** Number of security alerts
- **Active Tokens:** Currently valid tokens

### Alert Monitoring Panel
Shows detected suspicious activities:
- **High Severity (Red):** Scope violations, unauthorized access
- **Medium Severity (Orange):** API abuse, device changes
- **Low Severity (Yellow):** Minor anomalies

### Recent Activity Panel
Displays last 20 API requests with:
- User who made the request
- Endpoint accessed
- IP address
- Device/User-Agent
- HTTP method
- Timestamp

## Common Scenarios

### Scenario 1: Normal User Activity
```bash
# Login as user1
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"user1","password":"user123"}'

# Access own files (no alert)
curl -X GET http://localhost:5000/files/user1/read \
  -H "Authorization: TOKEN"
```

### Scenario 2: Scope Violation
```bash
# User tries to access admin endpoint
curl -X DELETE http://localhost:5000/admin/delete-user \
  -H "Authorization: USER_TOKEN"

# Result: Alert generated - "Scope Violation"
```

### Scenario 3: Unauthorized File Access
```bash
# user1 tries to access user2's files
curl -X GET http://localhost:5000/files/user2/read \
  -H "Authorization: USER1_TOKEN"

# Result: Alert generated - "Unauthorized Resource Access"
```

### Scenario 4: API Abuse
```bash
# Make 25+ rapid requests
for i in {1..25}; do
  curl -X GET http://localhost:5000/files/user1/read \
    -H "Authorization: TOKEN"
done

# Result: Alert generated - "API Abuse"
```

## Troubleshooting

### Port Already in Use
If you see "Address already in use":
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:5000 | xargs kill -9
```

### Cannot Connect to Services
Make sure both services are running:
```bash
# Check if services are running
curl http://localhost:5000
curl http://localhost:5001
```

### No Alerts Appearing
1. Make sure you're triggering actual violations
2. Check logs directory exists
3. Verify detection engine is running
4. Check browser console for errors

### Dashboard Not Updating
1. Check browser console for JavaScript errors
2. Verify API endpoints are accessible
3. Clear browser cache
4. Check if log files are being written

## Next Steps

1. **Explore Detection Rules**
   - Review `web_app/detection_engine.py`
   - Understand each detection rule
   - Customize thresholds

2. **Customize Users**
   - Edit `web_app/auth.py`
   - Add more users and roles
   - Define custom scopes

3. **Add More Endpoints**
   - Edit `web_app/app.py`
   - Create new protected endpoints
   - Test with different roles

4. **Enhance Dashboard**
   - Modify `templates/dashboard.html`
   - Add charts and graphs
   - Implement filtering

## Security Notes

⚠️ **This is a demonstration system**

For production use:
- Replace in-memory token storage with database
- Implement proper token expiration
- Add HTTPS/TLS encryption
- Use secure password hashing
- Add dashboard authentication
- Implement rate limiting
- Add comprehensive logging
- Use production WSGI server

## Support

For issues or questions:
1. Check ARCHITECTURE.md for system design
2. Review README.md for detailed documentation
3. Examine log files in `logs/` directory
4. Run test suite to verify functionality
