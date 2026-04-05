# Alert System Quick Reference

## 🚀 Quick Start

```bash
# 1. Start services
start_services.bat

# 2. Run demo
python demo_alert_system.py

# 3. View dashboard
http://localhost:5001/dashboard
```

## 📊 Alert Flow (One Line)

```
Request → Middleware → Monitor → Detection → Alert → Storage → API → Dashboard
```

## 🎯 8 Detection Rules

| # | Rule | Trigger | Severity |
|---|------|---------|----------|
| 1 | Multiple IP Usage | Different IPs | 🔴 High |
| 2 | High Request Frequency | >20 requests | 🟠 Medium |
| 3 | Scope Violation | Wrong permissions | 🔴 High |
| 4 | Unauthorized File Access | Other user's files | 🔴 High |
| 5 | Suspicious Device Usage | User-agent change | 🟠 Medium |
| 6 | Abnormal Endpoint Access | Privilege escalation | 🔴 High |
| 7 | Impossible Travel | Different IPs in short time | 🔴 High |
| 8 | Expired Token Usage | Token used after expiry | 🔴 High |

## 🔗 Key Files

```
web_app/detection_engine.py  → Generates alerts
web_app/middleware.py        → Triggers detection
logs/alerts.json             → Stores alerts
dashboard/dashboard_app.py   → Serves alerts API
templates/dashboard.html     → Displays alerts
static/dashboard.js          → Auto-refresh (5s)
```

## 📡 API Endpoints

```bash
# Get all alerts
GET http://localhost:5001/api/alerts

# Get statistics
GET http://localhost:5001/api/statistics

# Get activity
GET http://localhost:5001/api/activity
```

## 🧪 Test Commands

```bash
# Verify system
python verify_alert_system.py

# Run demo
python demo_alert_system.py

# Full test suite
python test_abuse_scenarios.py
```

## 🎨 Severity Colors

```
🔴 High   → Red    → Critical violations
🟠 Medium → Orange → Suspicious behavior
🟡 Low    → Yellow → Minor anomalies
```

## 📝 Alert Object

```json
{
  "alert_id": "ALERT001",
  "token": "abc123",
  "user": "user1",
  "type": "Scope Violation",
  "description": "User attempted admin endpoint",
  "endpoint": "/admin/delete-user",
  "severity": "High",
  "timestamp": "2026-03-11 14:22:10"
}
```

## ⚡ Trigger Alerts Manually

```bash
# 1. Login
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"user1","password":"user123"}'

# 2. Trigger scope violation
curl -X DELETE http://localhost:5000/admin/delete-user \
  -H "Authorization: YOUR_TOKEN"

# 3. Trigger unauthorized access
curl -X GET http://localhost:5000/files/user2/read \
  -H "Authorization: USER1_TOKEN"

# 4. Trigger API abuse (run 25 times)
for i in {1..25}; do
  curl -X GET http://localhost:5000/files/user1/read \
    -H "Authorization: YOUR_TOKEN"
done
```

## 📊 Dashboard Features

- ✅ System statistics panel
- ✅ Alert monitoring table
- ✅ Recent activity logs
- ✅ Auto-refresh (5 seconds)
- ✅ Color-coded severity
- ✅ Real-time updates

## 🔍 Troubleshooting

| Problem | Solution |
|---------|----------|
| No alerts appearing | Check both services running |
| Dashboard not updating | Check browser console |
| Alerts not generated | Verify detection engine |
| API not responding | Check port 5001 |

## 📚 Documentation

- `ALERT_SYSTEM.md` - Complete documentation
- `ALERT_IMPLEMENTATION.md` - Implementation details
- `demo_alert_system.py` - Automated demo
- `verify_alert_system.py` - System verification

## ✅ System Status

**FULLY CONNECTED AND OPERATIONAL** ✓

All components integrated:
- Alert generation ✓
- Alert storage ✓
- API endpoints ✓
- Dashboard display ✓
- Auto-refresh ✓
- Real-time updates ✓

---

**Ready to use!** Run `python demo_alert_system.py` to see it in action.
