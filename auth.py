import jwt
import bcrypt
from aiohttp.web import HTTPUnauthorized
from datetime import datetime, timedelta

SECRET_KEY = "supersecret"

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())

def create_token(user_id: int):
    payload = {"user_id": user_id, "exp": datetime.utcnow() + timedelta(hours=1)}
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

def decode_token(token: str):
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        raise HTTPUnauthorized(text="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPUnauthorized(text="Invalid token")
