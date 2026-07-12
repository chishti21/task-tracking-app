import httpx
from fastapi import HTTPException, status
from passlib.context import CryptContext

from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


# ---------------------------------------------------------------------------
# JWT service client
#
# The backend does NOT create or verify tokens itself - that's the JWT
# service's job. The backend just forwards requests to it. This keeps auth
# logic isolated in its own service, per the architecture.
#
# Expected JWT service contract:
#   POST {jwt_service_url}/token/generate  {"user_id": int, "username": str}
#       -> {"access_token": str, "token_type": "bearer"}
#   POST {jwt_service_url}/token/verify    {"token": str}
#       -> {"valid": true, "user_id": int, "username": str}
#       -> 401 if invalid/expired
# ---------------------------------------------------------------------------
def generate_token(user_id: int, username: str) -> dict:
    try:
        resp = httpx.post(
            f"{settings.jwt_service_url}/token/generate",
            json={"user_id": user_id, "username": username},
            timeout=5,
        )
    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Auth service unavailable",
        )

    if resp.status_code != 200:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate token",
        )
    return resp.json()


def verify_token(token: str) -> dict:
    try:
        resp = httpx.post(
            f"{settings.jwt_service_url}/token/verify",
            json={"token": token},
            timeout=5,
        )
    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Auth service unavailable",
        )

    if resp.status_code != 200:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
    return resp.json()