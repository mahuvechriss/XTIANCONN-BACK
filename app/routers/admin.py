from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session as DbSession

from ..database import get_db
from ..models import Session, Transaction, User
from ..schemas import AdminStats, TransactionOut, UserOut
from ..security import require_admin

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=AdminStats)
def stats(db: DbSession = Depends(get_db), _=Depends(require_admin)):
    users = db.query(func.count(User.id)).scalar() or 0
    txs = db.query(func.count(Transaction.id)).scalar() or 0
    revenue = (
        db.query(func.coalesce(func.sum(Transaction.amount_tzs), 0))
        .filter(Transaction.status == "success")
        .scalar()
        or 0
    )
    active = (
        db.query(func.count(Session.id)).filter(Session.active.is_(True)).scalar() or 0
    )
    return AdminStats(
        users=users, transactions=txs, revenue_tzs=int(revenue), active_sessions=active
    )


@router.get("/users", response_model=list[UserOut])
def users(db: DbSession = Depends(get_db), _=Depends(require_admin)):
    return db.query(User).order_by(User.created_at.desc()).all()


@router.get("/transactions", response_model=list[TransactionOut])
def transactions(db: DbSession = Depends(get_db), _=Depends(require_admin)):
    return db.query(Transaction).order_by(Transaction.created_at.desc()).all()
