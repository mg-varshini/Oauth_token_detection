import uuid
from datetime import datetime, timedelta

active_tokens = {}
TOKEN_EXPIRY_MINUTES = 30

def generate_token(username, role, scope, expires_minutes=TOKEN_EXPIRY_MINUTES):
    token_id  = str(uuid.uuid4())
    issued_at = datetime.now()
    token_data = {
        "user":       username,
        "role":       role,
        "scope":      scope,
        "token":      token_id,
        "timestamp":  issued_at.isoformat(),
        "expires_at": (issued_at + timedelta(minutes=expires_minutes)).isoformat()
    }
    active_tokens[token_id] = token_data
    return token_data

def validate_token(token_id):
    return active_tokens.get(token_id)

def is_token_expired(token_data):
    expires_at = datetime.fromisoformat(token_data["expires_at"])
    return datetime.now() > expires_at

def get_all_tokens():
    return active_tokens
