"""Admin authentication endpoints and shared API authorization helpers.

The backend fails closed: configure ADMIN_USERNAME, ADMIN_PASSWORD, and
AUTH_SECRET before importing the Flask app. Tokens are self-contained
HMAC-SHA256 signed bearer tokens.
"""
import base64
from functools import wraps
import hashlib
import hmac
import json
import os
import time

from flask import Blueprint, jsonify, request

auth_bp = Blueprint("auth", __name__)


def _required_setting(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(
            f"Missing required environment variable {name}. "
            "See README.md for local setup instructions."
        )
    return value


ADMIN_USERNAME = _required_setting("ADMIN_USERNAME")
ADMIN_PASSWORD = _required_setting("ADMIN_PASSWORD")
AUTH_SECRET = _required_setting("AUTH_SECRET")

if len(ADMIN_USERNAME) < 3:
    raise RuntimeError("ADMIN_USERNAME must contain at least 3 characters.")
password_character_classes = sum(
    (
        any(char.islower() for char in ADMIN_PASSWORD),
        any(char.isupper() for char in ADMIN_PASSWORD),
        any(char.isdigit() for char in ADMIN_PASSWORD),
        any(not char.isalnum() for char in ADMIN_PASSWORD),
    )
)
if len(ADMIN_PASSWORD) < 12 or password_character_classes < 3:
    raise RuntimeError(
        "ADMIN_PASSWORD must be at least 12 characters and use at least "
        "three character classes (lowercase, uppercase, digits, symbols)."
    )
if len(AUTH_SECRET.encode("utf-8")) < 32 or len(set(AUTH_SECRET)) < 16:
    raise RuntimeError(
        "AUTH_SECRET must be at least 32 bytes and contain at least "
        "16 distinct characters. Generate it with a cryptographically secure generator."
    )

try:
    TOKEN_TTL_SECONDS = int(os.environ.get("AUTH_TOKEN_TTL", str(30 * 24 * 3600)))
except ValueError as exc:
    raise RuntimeError("AUTH_TOKEN_TTL must be a positive integer number of seconds.") from exc
if TOKEN_TTL_SECONDS <= 0:
    raise RuntimeError("AUTH_TOKEN_TTL must be a positive integer number of seconds.")

ADMIN_PROFILE = {"role": "admin", "name": "Administrator"}


def _b64e(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _b64d(text: str) -> bytes:
    padding = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode(text + padding)


def _sign(payload_b64: str) -> str:
    signature = hmac.new(
        AUTH_SECRET.encode("utf-8"), payload_b64.encode("ascii"), hashlib.sha256
    ).digest()
    return _b64e(signature)


def create_token(username: str) -> str:
    """Build a signed, expiring token for the configured admin account."""
    now = int(time.time())
    payload = {"sub": username, "iat": now, "exp": now + TOKEN_TTL_SECONDS}
    payload_b64 = _b64e(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    return f"{payload_b64}.{_sign(payload_b64)}"


def verify_token(token: str):
    """Return the token payload if its signature and expiry are valid."""
    if not token or "." not in token:
        return None
    payload_b64, signature = token.split(".", 1)
    if not hmac.compare_digest(signature, _sign(payload_b64)):
        return None
    try:
        payload = json.loads(_b64d(payload_b64))
    except (ValueError, json.JSONDecodeError):
        return None
    if (
        not isinstance(payload, dict)
        or payload.get("sub") != ADMIN_USERNAME
        or not isinstance(payload.get("exp"), (int, float))
        or payload["exp"] < time.time()
    ):
        return None
    return payload


def _credentials_valid(username: str, password: str) -> bool:
    user_ok = hmac.compare_digest(username, ADMIN_USERNAME)
    pass_ok = hmac.compare_digest(password, ADMIN_PASSWORD)
    return user_ok and pass_ok


def _bearer_token() -> str:
    header = request.headers.get("Authorization", "")
    if header.lower().startswith("bearer "):
        return header[7:].strip()
    return ""


def authenticate_request():
    """Authenticate the current request, returning a 401 response on failure."""
    payload = verify_token(_bearer_token())
    if not payload:
        return jsonify({"error": "Authentication required or token is invalid/expired."}), 401
    request.user = payload
    return None


def require_admin(f):
    """Decorator retained for endpoints that declare their admin requirement."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        error = authenticate_request()
        if error is not None:
            return error
        return f(*args, **kwargs)

    return decorated_function


@auth_bp.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Expected a JSON object with username and password."}), 400
    username = str(data.get("username", "")).strip()
    password = str(data.get("password", ""))

    if not _credentials_valid(username, password):
        return jsonify({"error": "Invalid username or password."}), 401

    token = create_token(username)
    return jsonify({"token": token, "user": {"username": username, **ADMIN_PROFILE}})


@auth_bp.route("/api/auth/me", methods=["GET"])
def me():
    """Return the authenticated administrator profile."""
    payload = verify_token(_bearer_token())
    if not payload:
        return jsonify({"error": "Invalid or expired token."}), 401
    return jsonify({"user": {"username": payload["sub"], **ADMIN_PROFILE}})
