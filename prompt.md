Build Module 1 of a cybersecurity project called "OAuth Token Abuse Detection".
Create a demo web application using Python Flask that simulates an OAuth environment. In this module, the application should combine the functionality of an authentication server, resource server, and demo web interface in a single Flask application. The purpose of this module is to create a working system where users authenticate, receive access tokens, and access protected resources through API endpoints.
This environment will later be used to analyze token usage patterns, scope behavior, and access context to detect token abuse.
________________________________________
1. Technology Stack
Use the following technologies:
Backend
Python Flask
Frontend
HTML + CSS + minimal JavaScript
Storage
JSON files or in-memory dictionary (no database required)
Token format
Simple JSON token or UUID-based token
________________________________________
2. System Architecture
The Flask application should simulate three components:
Authentication Server
Handles user login and token generation.
Resource Server
Handles protected API endpoints and file access.
Demo Web Interface
Provides login pages and simple UI for testing API access.
All three components should run inside the same Flask application for simplicity.
________________________________________
3. User Authentication System
Create a login page:
/login
Users authenticate using username and password.
Use predefined users stored in the application.
Example users:
admin / admin123 / role: admin
user1 / user123 / role: user
user2 / user234 / role: user
After successful login:
•	validate credentials
•	determine the user's role
•	generate an access token
•	return the token to the client
________________________________________
4. Token Generation
After authentication, generate an OAuth-like access token.
The token should contain:
•	username
•	role
•	scope
•	token id
•	timestamp
Example token structure:
{
"user": "user1",
"role": "user",
"scope": ["read","write"],
"token": "generated_token_id"
}
Store active tokens in memory or JSON.
________________________________________
5. Role-Based Access Control (RBAC)
Define scopes for each role.
user1 scope:
read
write
user2 scope:
read
write
modify
admin scope:
read
write
delete
admin
Scopes determine which endpoints the token can access.
________________________________________
6. Protected API Endpoints (Resource Server)
Create protected endpoints that require token authentication.
User1 endpoints
GET  /files/user1/read
POST /files/user1/write
PUT  /files/user1/modify
User2 endpoints
GET  /files/user2/read
POST /files/user2/write
PUT  /files/user2/modify
DELETE /files/user2/delete
Admin endpoints
GET /admin/dashboard
DELETE /admin/delete-user
GET /admin/all-files
Each request must include an Authorization token.
Before processing a request the server must:
•	extract token from header
•	verify token validity
•	identify user role and scope
•	check whether endpoint is permitted
________________________________________
7. File Access Simulation
Create folders representing resources.
files/
   user1/
      notes.txt
      report.txt

   user2/
      data.txt
      project.txt

   admin/
      system_logs.txt
Access rules:
user1 → access only files inside user1 folder
user2 → access only files inside user2 folder
admin → access all folders
This structure allows simulation of authorized and unauthorized file access.
________________________________________
8. Token Validation Middleware
Implement middleware or a helper function that runs before protected endpoints.
Validation steps:
1.	extract Authorization token
2.	verify token exists
3.	check token validity
4.	identify role and scope
5.	verify endpoint permission
6.	allow or deny request
________________________________________
9. Project Folder Structure
oauth-token-detection/
│
app.py
auth.py
token_manager.py
file_manager.py
middleware.py
│
templates/
   login.html
   home.html
│
static/
   style.css
│
files/
   user1/
   user2/
   admin/
________________________________________
10. Login and Access Flow
User opens website
→ visits /login
User enters credentials
→ server verifies username and password
Server generates access token
User accesses protected endpoints using token.
________________________________________
11. Expected Outcome of Module 1
At the end of Module 1 the system should provide:
•	a working login page
•	predefined users and roles
•	token generation
•	role-based access control
•	protected API endpoints
•	simulated file resources
•	token validation mechanism
This environment will serve as the base platform for later modules, where token activity will be monitored to detect suspicious behavior based on:
•	token usage patterns
•	scope behavior
•	access context
Suspicious activity will later generate alerts displayed in the security monitoring dashboard.

Build Module 2 of the cybersecurity project "OAuth Token Abuse Detection".
Module 1 already created a demo web application using Python Flask that includes:
•	user authentication
•	token generation
•	role-based access control
•	protected API endpoints
•	simulated file access
Module 2 should implement a Token Activity Monitoring System that records and tracks how tokens are used when accessing API endpoints.
The goal of this module is to collect detailed token usage data that will later be analyzed to detect suspicious behavior based on:
•	token usage patterns
•	scope behavior
•	access context
________________________________________
1. Monitoring System Overview
Implement a monitoring layer that records information about every API request made using a token.
Whenever a protected endpoint is accessed, the system must:
1.	extract the token
2.	validate the token
3.	record request activity
4.	allow the request to proceed
Monitoring must happen before the request is processed.
________________________________________
2. Token Activity Logging
Create a logging system that records details about each token request.
Each log entry must include:
•	token ID
•	username
•	role
•	accessed endpoint
•	HTTP method
•	timestamp
•	IP address
•	User-Agent (device or browser)
•	request status (allowed or denied)
Example log entry:
{
 "token": "abc123xyz",
 "user": "user1",
 "role": "user",
 "endpoint": "/files/user1/read",
 "method": "GET",
 "ip": "192.168.1.10",
 "user_agent": "Mozilla Chrome",
 "timestamp": "2026-03-11 11:30:45",
 "status": "allowed"
}
________________________________________
3. IP Address Tracking
The monitoring system must capture the IP address of each request.
Use Flask request metadata to obtain the client IP.
Purpose:
•	detect multiple IP usage for the same token
•	detect suspicious network behavior
•	track where tokens are used
________________________________________
4. User-Agent Tracking
Capture the User-Agent header from each request.
Example values:
Mozilla/5.0 Chrome
python-requests/2.31
curl/7.88
This helps identify:
•	automated scripts
•	bot traffic
•	unexpected device usage
________________________________________
5. Request Frequency Tracking
Track how many requests each token makes within a specific time window.
For each token store:
•	total request count
•	timestamps of requests
Example monitoring data:
Token: abc123
Requests: 50
Time Window: 1 minute
This data will later be used to detect API abuse or request flooding.
________________________________________
6. Endpoint Access Tracking
Record which endpoints are accessed by each token.
Example:
user1 → /files/user1/read
user1 → /files/user1/write
user1 → /admin/delete-user
This allows later detection of:
•	abnormal endpoint usage
•	scope violations
________________________________________
7. Monitoring Data Storage
Store monitoring logs in one of the following formats:
Option 1 (Recommended)
JSON log file:
logs/token_activity.json
Option 2
In-memory Python list for quick access.
Each request should append a new record to the log.
Example JSON structure:
[
 {
  "token": "abc123",
  "user": "user1",
  "endpoint": "/files/user1/read",
  "ip": "192.168.1.10",
  "user_agent": "Chrome",
  "timestamp": "2026-03-11 11:30:45"
 }
]
________________________________________
8. Monitoring Middleware
Create a middleware or helper function that automatically records activity whenever a protected endpoint is accessed.
Steps:
1.	extract Authorization token
2.	validate token
3.	capture request metadata
4.	create monitoring log entry
5.	store log entry
6.	continue request processing
________________________________________
9. Project Folder Updates
Update the project structure to include monitoring components.
oauth-token-detection/
│
app.py
auth.py
token_manager.py
file_manager.py
middleware.py
monitor.py
│
logs/
   token_activity.json
│
templates/
static/
files/
Create a new module:
monitor.py
Responsibilities:
•	collect token activity
•	store monitoring logs
•	track request counts
•	track IP usage
•	track endpoints accessed
________________________________________
10. Monitoring Flow
The request processing flow should look like:
User sends API request
        ↓
Authorization token extracted
        ↓
Token validated
        ↓
Monitoring system logs activity
        ↓
API endpoint processes request
Monitoring must occur for every protected endpoint request.
________________________________________
11. Expected Outcome of Module 2
At the end of Module 2 the system should provide:
•	token activity logging
•	IP address tracking
•	user-agent monitoring
•	endpoint access tracking
•	request frequency tracking
•	stored activity logs for analysis
This monitoring data will be used in Module 3 to implement detection rules that identify suspicious token behavior based on:
•	token usage patterns
•	scope behavior
•	access context
Detected suspicious activity will later generate alerts displayed in the security dashboard.

Build Module 3 of the cybersecurity project "OAuth Token Abuse Detection".
Modules 1 and 2 already exist.
Module 1 implemented:
•	Flask demo web application
•	login system
•	predefined users and roles
•	OAuth-like token generation
•	role-based access control
•	protected API endpoints
•	simulated file access
Module 2 implemented:
•	token activity monitoring
•	request logging
•	IP address tracking
•	user-agent tracking
•	endpoint access tracking
•	request frequency tracking
•	activity logs stored in JSON
Module 3 must implement a Token Abuse Detection Engine that analyzes token activity logs and identifies suspicious behavior based on:
•	token usage patterns
•	scope behavior
•	access context
When suspicious behavior is detected, the system must generate security alerts and store them in an alerts log file.
________________________________________
1. Detection Engine Overview
Create a detection module that processes token activity logs produced in Module 2.
The detection engine should run whenever a new request log entry is created.
Processing flow:
Request received
→ token validated
→ activity logged
→ detection engine analyzes activity
→ if suspicious behavior detected → generate alert
________________________________________
2. Detection Rules to Implement
Implement the following detection rules.
Rule 1: Multiple IP Address Usage
Detect when the same token is used from multiple IP addresses within a short time window.
Example:
Token: abc123
192.168.1.10
45.77.21.90
Detection logic:
•	track IP addresses used per token
•	if a token appears from more than one IP within a short time → trigger alert
Alert type:
Token Usage Pattern Abuse
________________________________________
Rule 2: High Request Frequency
Detect excessive API requests from the same token.
Example:
Token: abc123
Requests: 120
Time window: 1 minute
Detection logic:
•	count requests per token
•	if requests exceed defined threshold → trigger alert
Alert type:
API Abuse / Request Flooding
________________________________________
Rule 3: Scope Violation Detection
Detect when a token attempts to access an endpoint outside its allowed scope.
Example:
Token scope:
read, write
User request:
DELETE /admin/delete-user
Detection logic:
•	compare token scope with endpoint permission
•	if scope does not allow the endpoint → trigger alert
Alert type:
Scope Violation
________________________________________
Rule 4: Unauthorized File Access
Detect when a user attempts to access another user's resources.
Example:
user1 token accessing:
/files/user2/data.txt
Detection logic:
•	check file path
•	compare with authenticated user
•	if mismatch → trigger alert
Alert type:
Unauthorized Resource Access
________________________________________
Rule 5: Suspicious Device Usage
Detect when a token suddenly appears with a different User-Agent.
Example:
Previous requests:
Mozilla Chrome
New request:
python-requests
Detection logic:
•	track user-agent per token
•	if sudden change occurs → trigger alert
Alert type:
Access Context Anomaly
________________________________________
Rule 6: Abnormal Endpoint Access
Detect when a token accesses endpoints that are unusual for the user.
Example:
Normal activity:
/files/user1/read
Suspicious activity:
/admin/delete-user
Detection logic:
•	track normal endpoints used by token
•	if a high-privilege endpoint is accessed → trigger alert
Alert type:
Suspicious Endpoint Access
________________________________________
3. Alert Generation
When a rule is triggered, generate an alert object.
Each alert must include:
•	alert_id
•	token
•	username
•	detection_type
•	description
•	endpoint
•	timestamp
•	severity level
Example alert structure:
{
"alert_id": "ALERT001",
"token": "abc123",
"user": "user1",
"type": "Scope Violation",
"description": "User attempted admin endpoint without permission",
"endpoint": "/admin/delete-user",
"timestamp": "2026-03-11 12:30:45",
"severity": "High"
}
________________________________________
4. Alert Storage
Store alerts inside a JSON file.
Example:
logs/alerts.json
Structure:
[
{
"alert_id": "ALERT001",
"token": "abc123",
"type": "Multiple IP Usage",
"timestamp": "2026-03-11 12:30:45"
}
]
________________________________________
5. Detection Engine File
Create a new Python module:
detection_engine.py
Responsibilities:
•	analyze token activity logs
•	apply detection rules
•	generate alerts
•	store alerts
________________________________________
6. Updated Project Structure
oauth-token-detection/
app.py
auth.py
token_manager.py
file_manager.py
middleware.py
monitor.py
detection_engine.py
logs/
token_activity.json
alerts.json
templates/
static/
files/
________________________________________
7. Detection Workflow
API Request
→ Token Validation
→ Activity Logged (Module 2)
→ Detection Engine Runs (Module 3)
→ Rules Evaluated
→ If suspicious → Alert Generated
________________________________________
8. Expected Outcome of Module 3
After implementing this module the system must:
•	analyze token activity logs
•	detect token misuse
•	identify suspicious token behavior
•	generate security alerts
•	store alerts for dashboard visualization
The alerts produced in this module will be displayed in Module 4 Security Dashboard.
Build Module 4 of the cybersecurity project "OAuth Token Abuse Detection".
Modules 1–3 already exist.
Module 1 implemented:
•	Flask demo web application
•	authentication server
•	token generation
•	role-based access control
•	protected API endpoints
•	simulated file resources
Module 2 implemented:
•	token activity monitoring
•	request logging
•	IP address tracking
•	user-agent tracking
•	endpoint access tracking
•	request frequency tracking
Module 3 implemented:
•	token abuse detection engine
•	detection rules
•	security alert generation
•	alerts stored in logs/alerts.json
Module 4 must implement a dynamic security monitoring dashboard that visualizes token activity and suspicious behavior in real time.
The dashboard should display alerts, token statistics, and recent activity logs.
________________________________________
1. Dashboard Overview
Create a web dashboard accessible at:
/dashboard
The dashboard should allow administrators to monitor:
•	suspicious token alerts
•	token activity logs
•	system statistics
•	abnormal behavior detection results
The dashboard must dynamically update when new alerts are generated.
________________________________________
2. Technology Stack
Backend
Python Flask
Frontend
HTML
CSS
Bootstrap (optional)
Dynamic updates
JavaScript with periodic API polling (AJAX or Fetch)
Data sources
logs/token_activity.json
logs/alerts.json
________________________________________
3. Dashboard Sections
The dashboard should contain the following components.
System Statistics Panel
Display overall system statistics.
Metrics to display:
•	total tokens issued
•	total API requests
•	number of suspicious alerts
•	number of active tokens
Example display:
System Statistics
Total Tokens Issued: 15
Total API Requests: 320
Suspicious Alerts: 5
Active Tokens: 10
These statistics should be calculated from the monitoring logs.
________________________________________
Alert Monitoring Panel
Display alerts generated in Module 3.
Read data from:
logs/alerts.json
Display alerts in a table.
Example table columns:
Alert ID
User
Token
Alert Type
Endpoint
Severity
Timestamp
Example:
Alert ID	User	Token	Type	Endpoint	Severity	Time
ALERT001	user1	abc123	Scope Violation	/admin/delete-user	High	12:30
ALERT002	user2	xyz456	Multiple IP Usage	/files/user2/read	Medium	12:35
________________________________________
Recent Token Activity Panel
Display recent API requests from the activity logs.
Read data from:
logs/token_activity.json
Show the most recent requests.
Example columns:
User
Endpoint
IP Address
Device (User-Agent)
Request Method
Timestamp
Example:
User	Endpoint	IP	Device	Method	Time
user1	/files/user1/read	192.168.1.10	Chrome	GET	12:20
user2	/files/user2/write	192.168.1.15	Firefox	POST	12:21
________________________________________
4. Dynamic Updates
The dashboard must automatically update when new logs or alerts appear.
Implement dynamic updates using JavaScript.
Approach:
Create backend APIs:
/api/alerts
/api/activity
/api/statistics
The frontend dashboard will call these APIs every few seconds.
Example update interval:
5 seconds
JavaScript fetch example:
fetch('/api/alerts')
This ensures the dashboard updates without refreshing the page.
________________________________________
5. Alert Highlighting
Highlight critical alerts visually.
Example alert severity colors:
High severity → red
Medium severity → orange
Low severity → yellow
Example display:
⚠ Scope Violation Detected
User attempted admin endpoint
________________________________________
6. Backend API Endpoints
Create APIs that provide data to the dashboard.
GET /api/alerts
Returns alert list from alerts.json
GET /api/activity
Returns token activity logs
GET /api/statistics
Returns calculated statistics
Example statistics response:
{
"total_tokens": 15,
"total_requests": 320,
"suspicious_alerts": 5,
"active_tokens": 10
}
________________________________________
7. Dashboard Layout
Design a simple security dashboard layout.
Header:
OAuth Token Abuse Detection Dashboard
Sections:
System Statistics
Alert Monitoring Table
Recent Token Activity Table
Example structure:
________________________________________
OAuth Token Abuse Detection Dashboard
System Statistics
Total Tokens: 15
Suspicious Alerts: 5
Recent Alerts
ALERT001 Scope Violation user1
ALERT002 Multiple IP user2
Recent Activity
user1 → /files/user1/read
user2 → /files/user2/write
________________________________________
8. Project Folder Updates
Update the project structure.
oauth-token-detection/
app.py
auth.py
token_manager.py
monitor.py
detection_engine.py
logs/
token_activity.json
alerts.json
templates/
dashboard.html
login.html
static/
style.css
dashboard.js
files/
________________________________________
9. Dashboard Workflow
API request made by user
→ activity logged (Module 2)
Detection engine analyzes logs (Module 3)
→ suspicious activity detected
Alert generated and stored
Dashboard fetches alerts via API
→ displays alerts dynamically
________________________________________
10. Expected Outcome
At the end of Module 4 the system should provide:
•	a dynamic security monitoring dashboard
•	real-time alert visualization
•	token activity display
•	token statistics panel
•	automatic dashboard updates
The dashboard should function similarly to a SOC monitoring interface for OAuth token misuse detection.


