from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session as DbSession

from ..database import SessionLocal
from ..models import Package, Session, Transaction


def activate_session(db: DbSession, tx: Transaction) -> Session:
    """Create an active connection session from a successful transaction."""
    pkg = db.get(Package, tx.package_id)
    now = datetime.now(timezone.utc)

    # one active session per user: close any previous ones
    prev = (
        db.query(Session)
        .filter(Session.user_id == tx.user_id, Session.active.is_(True))
        .all()
    )
    for s in prev:
        s.active = False

    expires = (
        now + timedelta(minutes=pkg.duration_minutes)
        if pkg and pkg.duration_minutes > 0
        else None
    )
    session = Session(
        user_id=tx.user_id,
        package_id=tx.package_id,
        package_name=tx.package_name,
        started_at=now,
        expires_at=expires,
        total_data_mb=pkg.data_mb if pkg else 0,
        speed_mbps=pkg.speed_mbps if pkg else 10,
        active=True,
    )
    db.add(session)
    return session


def apply_result(
    db: DbSession, reference: str, status: str, provider_ref: str | None
) -> Transaction | None:
    tx = db.query(Transaction).filter(Transaction.reference == reference).first()
    if tx is None or tx.status != "pending":
        return tx
    tx.status = status
    if provider_ref:
        tx.provider_ref = provider_ref
    if status == "success":
        activate_session(db, tx)
    db.commit()
    return tx


async def apply_result_bg(reference: str, status: str, provider_ref: str | None):
    """Background-safe variant used by the sandbox provider callback."""
    db = SessionLocal()
    try:
        apply_result(db, reference, status, provider_ref)
    finally:
        db.close()
