USERS = {
    "admin": {"password": "admin123", "role": "admin"},
    "user1": {"password": "user123", "role": "user"},
    "user2": {"password": "user234", "role": "user"}
}

ROLE_SCOPES = {
    "user": ["read", "write"],
    "admin": ["read", "write", "delete", "admin"]
}

def authenticate(username, password):
    user = USERS.get(username)
    if user and user["password"] == password:
        return {"username": username, "role": user["role"]}
    return None

def get_user_scope(role):
    if role == "admin":
        return ROLE_SCOPES["admin"]
    return ROLE_SCOPES.get(role, ["read", "write"])
