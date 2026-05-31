from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DbSession

from ..database import get_db
from ..models import Session, Transaction, User
from ..schemas import SessionOut, TransactionOut
from ..security import get_current_user

router = APIRouter(tags=["sessions"])


def _is_expired(s: Session) -> bool:
    if s.expires_at is not None:
        exp = s.expires_at
        if exp.tzinfo is None:
            exp = exp.replace(tzinfo=timezone.utc)
        if datetime.now(timezone.utc) >= exp:
            return True
    if s.total_data_mb > 0 and s.used_data_mb >= s.total_data_mb:
        return True
    return False


@router.get("/sessions/current", response_model=SessionOut | None)
def current_session(
    db: DbSession = Depends(get_db), user: User = Depends(get_current_user)
):
    s = (
        db.query(Session)
        .filter(Session.user_id == user.id, Session.active.is_(True))
        .order_by(Session.started_at.desc())
        .first()
    )
    if s is None:
        return None
    if _is_expired(s):
        s.active = False
        db.commit()
        return None
    return s


@router.get("/transactions", response_model=list[TransactionOut])
def my_transactions(
    db: DbSession = Depends(get_db), user: User = Depends(get_current_user)
):
    return (
        db.query(Transaction)
        .filter(Transaction.user_id == user.id)
        .order_by(Transaction.created_at.desc())
        .all()
    )


@router.post("/sessions/usage", response_model=SessionOut)
def report_usage(
    used_data_mb: float,
    db: DbSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Client reports cumulative data used; server enforces the cap."""
    s = (
        db.query(Session)
        .filter(Session.user_id == user.id, Session.active.is_(True))
        .order_by(Session.started_at.desc())
        .first()
    )
    if s is None:
        raise HTTPException(status_code=404, detail="No active session")
    s.used_data_mb = max(s.used_data_mb, used_data_mb)
    if _is_expired(s):
        s.active = False
    db.commit()
    db.refresh(s)
    return s
