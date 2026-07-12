from fastapi import FastAPI, HTTPException, status

from app.schemas import (
    GenerateTokenRequest,
    TokenResponse,
    VerifyTokenRequest,
    VerifyTokenResponse,
)
from app.security import create_access_token, decode_access_token, PyJWTError

app = FastAPI(title="JWT Auth Service", version="1.0.0")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/token/generate", response_model=TokenResponse)
def generate_token(payload: GenerateTokenRequest):
    token = create_access_token(user_id=payload.user_id, username=payload.username)
    return TokenResponse(access_token=token)


@app.post("/token/verify", response_model=VerifyTokenResponse)
def verify_token(payload: VerifyTokenRequest):
    try:
        decoded = decode_access_token(payload.token)
    except PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    return VerifyTokenResponse(
        valid=True,
        user_id=int(decoded["sub"]),
        username=decoded["username"],
    )