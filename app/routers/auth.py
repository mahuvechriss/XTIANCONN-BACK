from fastapi import APIRouter, Depends, Form, HTTPException, status
from sqlalchemy.orm import Session as DbSession

from ..database import get_db
from ..models import User
from ..schemas import LoginIn, RegisterIn, TokenOut, UserOut
from ..security import create_access_token, get_current_user, hash_pin, verify_pin
from ..utils import normalize_phone

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenOut)
def register(data: RegisterIn, db: DbSession = Depends(get_db)):
    phone = normalize_phone(data.phone)
    if db.query(User).filter(User.phone == phone).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this phone already exists.",
        )
    user = User(
        name=data.name.strip(),
        phone=phone,
        pin_hash=hash_pin(data.pin),
        email=(data.email or None),
        is_admin=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return TokenOut(access_token=create_access_token(user.id), user=UserOut.model_validate(user))


@router.post("/login", response_model=TokenOut)
def login(data: LoginIn, db: DbSession = Depends(get_db)):
    phone = normalize_phone(data.phone)
    user = db.query(User).filter(User.phone == phone).first()
    if user is None or not verify_pin(data.pin, user.pin_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid phone number or PIN.",
        )
    return TokenOut(access_token=create_access_token(user.id), user=UserOut.model_validate(user))


@router.post("/token", include_in_schema=False)
def token(username: str = Form(...), password: str = Form(...), db: DbSession = Depends(get_db)):
    """OAuth2 password form support so Swagger's Authorize button works."""
    phone = normalize_phone(username)
    user = db.query(User).filter(User.phone == phone).first()
    if user is None or not verify_pin(password, user.pin_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"access_token": create_access_token(user.id), "token_type": "bearer"}


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return UserOut.model_validate(user)
