from flask import Flask, render_template, jsonify
from datetime import datetime
import json
import os
import sys

app = Flask(__name__, 
            template_folder='../templates',
            static_folder='../static')

LOGS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'logs')
ACTIVITY_LOG = os.path.join(LOGS_DIR, 'token_activity.json')
ALERTS_LOG = os.path.join(LOGS_DIR, 'alerts.json')

@app.context_processor
def inject_datetime():
    import datetime
    return dict(datetime=datetime)

def read_json_file(filepath):
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r') as f:
                return json.load(f)
        except:
            return []
    return []

def get_dashboard_context():
    activity = read_json_file(ACTIVITY_LOG)
    alerts = read_json_file(ALERTS_LOG)
    tokens = set(log.get('token', '') for log in activity)
    return {
        'datetime': datetime,
        'total_requests': len(activity),
        'total_alerts': len(alerts),
        'active_users': len(set(log.get('user', '') for log in activity if log.get('user'))),
        'recent_alerts': alerts[-5:],
        'activity': list(reversed(activity[-15:]))
    }

@app.route('/')
def index():
    return render_template('dashboard.html', **get_dashboard_context())

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html', **get_dashboard_context())

@app.route('/alerts')
def alerts_page():
    alerts = read_json_file(ALERTS_LOG)
    return render_template('alerts.html', alerts=alerts)

@app.route('/activity')
def activity_page():
    activity = read_json_file(ACTIVITY_LOG)
    # Get unique users for filter dropdown
    users = list(set(log.get('user', '') for log in activity if log.get('user')))
    return render_template('activity.html', activities=activity, users=users)

@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    alerts = read_json_file(ALERTS_LOG)
    return jsonify(alerts), 200

@app.route('/api/activity', methods=['GET'])
def get_activity():
    activity = read_json_file(ACTIVITY_LOG)
    return jsonify(activity[-20:]), 200

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    activity = read_json_file(ACTIVITY_LOG)
    alerts = read_json_file(ALERTS_LOG)
    
    tokens = set()
    for log in activity:
        tokens.add(log.get('token', ''))
    
    stats = {
        "total_tokens": len(tokens),
        "total_requests": len(activity),
        "suspicious_alerts": len(alerts),
        "active_tokens": len(tokens)
    }
    return jsonify(stats), 200

if __name__ == '__main__':
    print("=" * 60)
    print("SECURITY MONITORING DASHBOARD")
    print("=" * 60)
    print("Running on: http://localhost:5001")
    print("Security analysts can monitor token abuse detection")
    print("=" * 60)
    app.run(debug=True, port=5001)
