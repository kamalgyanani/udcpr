from passlib.context import CryptContext
from itsdangerous import URLSafeTimedSerializer
from fastapi import Request, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import User
from app.dependencies import get_db
from config import Config

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
serializer = URLSafeTimedSerializer(Config.SECRET_KEY)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_session_token(user_id: int):
    return serializer.dumps(user_id)

def get_user_id_from_token(token: str):
    try:
        return serializer.loads(token, max_age=86400) # 1 day expiration
    except Exception:
        return None

def get_current_user(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("session")
    if not token:
        return None

    user_id = get_user_id_from_token(token)
    if not user_id:
        return None

    user = db.query(User).filter(User.id == user_id).first()
    return user

def get_current_active_user(user: User = Depends(get_current_user)):
    if not user:
        # For routes that REQUIRE auth, we raise exception.
        # For templates, we often check explicitly.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user
