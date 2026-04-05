# Project Structure

```
OAUTH/
│
├── web_app/                          # User Web Application (Port 5000)
│   ├── app.py                        # Main Flask application
│   ├── auth.py                       # User authentication
│   ├── token_manager.py              # Token generation & validation
│   ├── monitor.py                    # Activity logging
│   ├── detection_engine.py           # Abuse detection rules
│   ├── middleware.py                 # Token validation middleware
│   └── file_manager.py               # File access control
│
├── dashboard/                        # Security Dashboard (Port 5001)
│   └── dashboard_app.py              # Dashboard Flask application
│
├── logs/                             # Shared Log Files
│   ├── token_activity.json           # Token usage logs
│   └── alerts.json                   # Security alerts
│
├── templates/                        # HTML Templates
│   ├── login.html                    # Login page
│   └── dashboard.html                # Security dashboard
│
├── static/                           # Static Assets
│   ├── style.css                     # Styling
│   └── dashboard.js                  # Dashboard JavaScript
│
├── files/                            # Simulated File Resources
│   ├── user1/
│   │   ├── notes.txt
│   │   └── report.txt
│   ├── user2/
│   │   ├── data.txt
│   │   └── project.txt
│   └── admin/
│       └── system_logs.txt
│
├── requirements.txt                  # Python dependencies
├── start_services.py                 # Startup script for both services
├── test_abuse_scenarios.py           # Test suite
├── README.md                         # Main documentation
├── ARCHITECTURE.md                   # Architecture details
├── QUICKSTART.md                     # Quick start guide
└── PROJECT_STRUCTURE.md              # This file
```

## File Descriptions

### Web Application Files

**app.py**
- Main Flask application for user operations
- Handles authentication, token generation, and API endpoints
- Runs on port 5000

**auth.py**
- User authentication logic
- Predefined users: admin, user1, user2
- Role-based scope assignment

**token_manager.py**
- Token generation with UUID
- Token validation
- In-memory token storage

**monitor.py**
- Logs all API requests
- Tracks IP addresses, user-agents, endpoints
- Writes to logs/token_activity.json

**detection_engine.py**
- 8 detection rules for abuse detection
- Generates security alerts
- Writes to logs/alerts.json

**middleware.py**
- Token validation decorator
- Integrates monitoring and detection
- Applied to all protected endpoints

**file_manager.py**
- File access control logic
- Role-based file permissions

### Dashboard Files

**dashboard_app.py**
- Security monitoring dashboard
- Reads from shared log files
- Provides APIs for dashboard data
- Runs on port 5001

### Template Files

**login.html**
- User login interface
- Displays generated tokens
- Test user credentials

**dashboard.html**
- Security monitoring interface
- Statistics panel
- Alert table
- Activity logs

### Static Files

**style.css**
- Styling for login and dashboard
- Responsive design
- Severity-based color coding

**dashboard.js**
- Auto-refresh functionality
- Fetches data from APIs
- Updates dashboard every 5 seconds

### Utility Files

**start_services.py**
- Launches both services simultaneously
- Manages process lifecycle

**test_abuse_scenarios.py**
- Automated test suite
- Tests all detection rules
- Generates sample alerts

## Service Communication

```
┌─────────────────┐         ┌─────────────────┐
│   Web App       │         │   Dashboard     │
│   (Port 5000)   │         │   (Port 5001)   │
└────────┬────────┘         └────────┬────────┘
         │                           │
         │ WRITES                    │ READS
         ▼                           ▼
    ┌────────────────────────────────────┐
    │      Shared Log Files              │
    │  - logs/token_activity.json        │
    │  - logs/alerts.json                │
    └────────────────────────────────────┘
```

## Key Features by Module

### Module 1: OAuth Environment
- User authentication
- Token generation
- Protected endpoints
- File access simulation

### Module 2: Monitoring
- Activity logging
- IP tracking
- User-agent tracking
- Request frequency tracking

### Module 3: Detection
- Multiple IP usage detection
- High request frequency detection
- Scope violation detection
- Unauthorized access detection
- Device change detection
- Abnormal endpoint access detection

### Module 4: Dashboard
- Real-time statistics
- Alert visualization
- Activity monitoring
- Auto-refresh updates
