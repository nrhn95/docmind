import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from app.core.config import settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# Day 1 only: in-memory "database". You replace this with Postgres on Day 2.
USERS: dict[str, str] = {}   # email -> password hash

async def get_current_user(token: str = Depends(oauth2_scheme)) -> str:
    error = HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token")
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    except jwt.PyJWTError:
        raise error
    email = payload.get("sub")
    if email not in USERS:
        raise error
    return email