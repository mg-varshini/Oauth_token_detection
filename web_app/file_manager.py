import os

def check_file_access(username, role, filepath):
    if role == "admin":
        return True
    if username in filepath:
        return True
    return False

def get_file_content(filepath):
    try:
        with open(filepath, 'r') as f:
            return f.read()
    except:
        return "File not found"
