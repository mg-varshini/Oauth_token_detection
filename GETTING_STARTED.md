# Getting Started with OAuth Token Abuse Detection

## 🚀 Quick Start (3 Steps)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Start Services

**Windows:**
```bash
start_services.bat
```

**Linux/Mac or Manual:**
```bash
# Terminal 1
cd web_app
python app.py

# Terminal 2
cd dashboard
python dashboard_app.py
```

### Step 3: Access the System

- **User Application**: http://localhost:5000
- **Security Dashboard**: http://localhost:5001/dashboard

## 📋 Test Credentials

| Username | Password  | Role  | Scope                    |
|----------|-----------|-------|--------------------------|
| admin    | admin123  | admin | read, write, delete, admin |
| user1    | user123   | user  | read, write              |
| user2    | user234   | user  | read, write              |

## 🎯 Basic Usage

### 1. Login and Get Token

1. Open http://localhost:5000
2. Enter credentials (e.g., user1 / user123)
3. Click "Login"
4. Copy the generated token

### 2. Make API Requests

**Using curl:**
```bash
# Replace YOUR_TOKEN with the token from step 1
curl -X GET http://localhost:5000/files/user1/read \
  -H "Authorization: YOUR_TOKEN"
```

**Using Postman:**
1. Create new GET request
2. URL: http://localhost:5000/files/user1/read
3. Headers: Authorization: YOUR_TOKEN
4. Send

### 3. View Security Dashboard

1. Open http://localhost:5001/dashboard
2. Watch real-time updates
3. See alerts and activity logs

## 🧪 Run Automated Tests

```bash
python test_abuse_scenarios.py
```

This will:
- Login as multiple users
- Perform normal operations
- Trigger abuse scenarios
- Generate alerts
- Show results

## 📊 Understanding the Dashboard

### System Statistics
- **Total Tokens**: Number of unique tokens issued
- **Total Requests**: All API requests made
- **Suspicious Alerts**: Security alerts generated
- **Active Tokens**: Currently valid tokens

### Alert Panel
Shows detected suspicious activities with severity levels:
- 🔴 **High** (Red): Scope violations, unauthorized access
- 🟠 **Medium** (Orange): API abuse, device changes
- 🟡 **Low** (Yellow): Minor anomalies

### Activity Panel
Shows recent API requests with:
- User who made the request
- Endpoint accessed
- IP address
- Device/User-Agent
- HTTP method
- Timestamp

## 🔍 Testing Detection Rules

### Rule 1: Multiple IP Usage
```bash
# Login from different locations (simulated by different requests)
# The system will detect if same token used from different IPs
```

### Rule 2: High Request Frequency
```bash
# Make 25+ rapid requests
for i in {1..25}; do
  curl -X GET http://localhost:5000/files/user1/read \
    -H "Authorization: YOUR_TOKEN"
done
```

### Rule 3: Scope Violation
```bash
# User tries to access admin endpoint
curl -X DELETE http://localhost:5000/admin/delete-user \
  -H "Authorization: USER_TOKEN"
```

### Rule 4: Unauthorized File Access
```bash
# user1 tries to access user2's files
curl -X GET http://localhost:5000/files/user2/read \
  -H "Authorization: USER1_TOKEN"
```

### Rule 5: Suspicious Device Usage
```bash
# Change user-agent to simulate automated script
curl -X GET http://localhost:5000/files/user1/read \
  -H "Authorization: YOUR_TOKEN" \
  -H "User-Agent: python-requests/2.31"
```

### Rule 6: Abnormal Endpoint Access
```bash
# Regular user tries admin endpoint
curl -X GET http://localhost:5000/admin/dashboard \
  -H "Authorization: USER_TOKEN"
```

## 📁 Available API Endpoints

### User Endpoints
```
GET  /files/user1/read      - Read user1 files
POST /files/user1/write     - Write user1 files
PUT  /files/user1/modify    - Modify user1 files

GET  /files/user2/read      - Read user2 files
POST /files/user2/write     - Write user2 files
PUT  /files/user2/modify    - Modify user2 files
DELETE /files/user2/delete  - Delete user2 files (requires delete scope)
```

### Admin Endpoints
```
GET    /admin/dashboard     - Admin dashboard
DELETE /admin/delete-user   - Delete user
GET    /admin/all-files     - Access all files
```

### Dashboard APIs
```
GET /api/alerts             - Get security alerts
GET /api/activity           - Get token activity
GET /api/statistics         - Get system statistics
```

## 🛠️ Troubleshooting

### Services Won't Start

**Port already in use:**
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:5000 | xargs kill -9
```

### Dashboard Not Updating

1. Check browser console for errors (F12)
2. Verify both services are running
3. Clear browser cache
4. Check if log files exist in `logs/` directory

### No Alerts Appearing

1. Make sure you're triggering actual violations
2. Check `logs/alerts.json` file exists
3. Verify detection engine is running
4. Try the automated test script

### Cannot Connect to Services

```bash
# Check if services are running
curl http://localhost:5000
curl http://localhost:5001

# Check Python is installed
python --version

# Check dependencies
pip list | grep Flask
```

## 📚 Documentation

- **README.md** - Main documentation
- **QUICKSTART.md** - Quick start guide
- **ARCHITECTURE.md** - System architecture details
- **PROJECT_STRUCTURE.md** - File structure
- **IMPROVEMENT_SUMMARY.md** - Architecture improvements
- **BEFORE_AFTER_COMPARISON.md** - Visual comparison

## 🎓 Learning Path

1. **Start Here**: Read README.md
2. **Quick Test**: Run start_services.bat
3. **Understand**: Read ARCHITECTURE.md
4. **Experiment**: Run test_abuse_scenarios.py
5. **Customize**: Modify detection rules
6. **Extend**: Add new endpoints

## 💡 Tips

- Keep both terminal windows open to see logs
- Dashboard auto-refreshes every 5 seconds
- Check `logs/` directory for detailed activity
- Use Postman for easier API testing
- Try different user roles to see access control

## 🔐 Security Notes

⚠️ **This is a demonstration system**

For production:
- Add proper authentication to dashboard
- Use database instead of JSON files
- Implement HTTPS/TLS
- Add rate limiting
- Use secure password hashing
- Implement token expiration
- Add comprehensive logging
- Use production WSGI server (Gunicorn)

## 🚀 Next Steps

1. **Explore the code** in `web_app/` and `dashboard/`
2. **Customize detection rules** in `detection_engine.py`
3. **Add new users** in `auth.py`
4. **Create new endpoints** in `app.py`
5. **Enhance dashboard** in `templates/dashboard.html`

## 📞 Need Help?

1. Check the documentation files
2. Review log files in `logs/` directory
3. Run the test suite to verify functionality
4. Check the code comments for explanations

## 🎉 Success Indicators

You'll know it's working when:
- ✅ Both services start without errors
- ✅ You can login at http://localhost:5000
- ✅ Dashboard shows at http://localhost:5001/dashboard
- ✅ API requests return responses
- ✅ Alerts appear when violations occur
- ✅ Dashboard updates automatically

Happy monitoring! 🔍🛡️
