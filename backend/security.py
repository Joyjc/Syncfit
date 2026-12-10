import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
import jwt
from pwdlib import PasswordHash
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from dotenv import load_dotenv
from backend.database import get_db
from backend.models import Personal

load_dotenv(Path(__file__).resolve().parent / ".env")
_password_hash = PasswordHash.recommended()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def hash_password(password: str) -> str:
    return _password_hash.hash(password)

def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _password_hash.verify(password, password_hash)
    except Exception:
        return False

def create_access_token(personal_id: int) -> str:
    secret = os.getenv("JWT_SECRET")
    if not secret or len(secret) < 32:
        raise RuntimeError("JWT_SECRET deve estar configurado com pelo menos 32 caracteres.")
    expires = datetime.now(timezone.utc) + timedelta(minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")))
    return jwt.encode({"sub": str(personal_id), "exp": expires}, secret, algorithm="HS256")

def get_current_personal(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> Personal:
    unauthorized = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Sessão inválida ou expirada", headers={"WWW-Authenticate": "Bearer"})
    secret = os.getenv("JWT_SECRET")
    if not secret or len(secret) < 32:
        raise HTTPException(status_code=503, detail="JWT_SECRET não configurado corretamente no servidor")
    try:
        payload = jwt.decode(token, secret, algorithms=["HS256"])
        personal_id = int(payload["sub"])
    except Exception:
        raise unauthorized
    personal = db.query(Personal).filter(Personal.id == personal_id).first()
    if not personal:
        raise unauthorized
    return personal
