from functools import wraps
from flask import request, jsonify
import token_manager
import monitor
import detection_engine

def require_token(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')

        if not token:
            return jsonify({"error": "Token required"}), 401

        token_data = token_manager.validate_token(token)

        if not token_data:
            return jsonify({"error": "Invalid token"}), 401

        ip         = request.headers.get('X-Forwarded-For', request.remote_addr)
        user_agent = request.headers.get('User-Agent', 'Unknown')
        endpoint   = request.path
        method     = request.method

        # Rule 8: log and alert BEFORE blocking — so the attempt is recorded
        log_entry = monitor.log_activity(token_data, endpoint, method, ip, user_agent, "allowed")
        all_logs  = monitor.get_activity_logs()
        detection_engine.analyze_activity(log_entry, all_logs, token_data)

        # Block expired token after logging
        if token_manager.is_token_expired(token_data):
            return jsonify({"error": "Token expired"}), 401

        return f(token_data, *args, **kwargs)

    return decorated_function
