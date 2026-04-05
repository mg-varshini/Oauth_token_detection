from flask import Flask, render_template, request, jsonify
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import auth
import token_manager
import file_manager
import monitor
import detection_engine
from middleware import require_token

app = Flask(__name__, 
            template_folder='../templates',
            static_folder='../static')

@app.route('/')
def index():
    return render_template('login.html')

@app.route('/home')
def home():
    return render_template('home.html')

@app.route('/files')
def files_page():
    return render_template('files.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')
    
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    expires_minutes = data.get('expires_minutes')
    
    user = auth.authenticate(username, password)
    
    if user:
        scope = auth.get_user_scope(user['role'])
        if isinstance(expires_minutes, int):
            token_data = token_manager.generate_token(user['username'], user['role'], scope, expires_minutes=expires_minutes)
        else:
            token_data = token_manager.generate_token(user['username'], user['role'], scope)
        return jsonify(token_data), 200

    return jsonify({"error": "Invalid credentials"}), 401

@app.route('/files/<user>/read', methods=['GET'])
@require_token
def read_file(token_data, user):
    if file_manager.check_file_access(token_data['user'], token_data['role'], f"files/{user}"):
        return jsonify({"message": f"Reading files for {user}", "status": "success"}), 200
    return jsonify({"error": "Access denied"}), 403

@app.route('/files/<user>/write', methods=['POST'])
@require_token
def write_file(token_data, user):
    if file_manager.check_file_access(token_data['user'], token_data['role'], f"files/{user}"):
        return jsonify({"message": f"Writing files for {user}", "status": "success"}), 200
    return jsonify({"error": "Access denied"}), 403

@app.route('/files/<user>/modify', methods=['PUT'])
@require_token
def modify_file(token_data, user):
    if file_manager.check_file_access(token_data['user'], token_data['role'], f"files/{user}"):
        return jsonify({"message": f"Modifying files for {user}", "status": "success"}), 200
    return jsonify({"error": "Access denied"}), 403

@app.route('/files/<user>/delete', methods=['DELETE'])
@require_token
def delete_file(token_data, user):
    if "delete" in token_data['scope']:
        return jsonify({"message": f"Deleting files for {user}", "status": "success"}), 200
    return jsonify({"error": "Insufficient permissions"}), 403

@app.route('/admin/dashboard', methods=['GET'])
@require_token
def admin_dashboard_api(token_data):
    if token_data['role'] == 'admin':
        return jsonify({"message": "Admin dashboard access granted"}), 200
    return jsonify({"error": "Admin access required"}), 403

@app.route('/admin/delete-user', methods=['DELETE'])
@require_token
def delete_user(token_data):
    if token_data['role'] == 'admin':
        return jsonify({"message": "User deleted"}), 200
    return jsonify({"error": "Admin access required"}), 403

@app.route('/admin/all-files', methods=['GET'])
@require_token
def all_files(token_data):
    if token_data['role'] == 'admin':
        return jsonify({"message": "All files retrieved"}), 200
    return jsonify({"error": "Admin access required"}), 403

if __name__ == '__main__':
    print("=" * 60)
    print("USER WEB APPLICATION SERVER")
    print("=" * 60)
    print("Running on: http://localhost:5000")
    print("Users can login and access protected resources")
    print("=" * 60)
    app.run(debug=True, port=5000)
