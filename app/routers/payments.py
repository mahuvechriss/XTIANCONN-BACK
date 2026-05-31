import random
import string

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DbSession

from ..database import get_db
from ..models import Package, Transaction, User
from ..schemas import (
    PaymentInitiateIn,
    PaymentInitiateOut,
    TransactionOut,
    WebhookIn,
)
from ..security import get_current_user
from ..services.fulfillment import apply_result, apply_result_bg
from ..services.payment_provider import get_provider

router = APIRouter(prefix="/payments", tags=["payments"])

VALID_CHANNELS = {"mpesa", "airtel", "tigo", "halopesa", "card", "voucher"}


def _reference() -> str:
    return "XC" + "".join(random.choices(string.ascii_uppercase + string.digits, k=8))


@router.post("/initiate", response_model=PaymentInitiateOut)
async def initiate(
    data: PaymentInitiateIn,
    db: DbSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if data.channel not in VALID_CHANNELS:
        raise HTTPException(status_code=400, detail="Unsupported payment channel")
    pkg = db.get(Package, data.package_id)
    if pkg is None or not pkg.active:
        raise HTTPException(status_code=404, detail="Package not available")

    tx = Transaction(
        reference=_reference(),
        user_id=user.id,
        package_id=pkg.id,
        package_name=pkg.name,
        amount_tzs=pkg.price_tzs,
        channel=data.channel,
        payer_ref=data.payer_ref or user.phone,
        status="pending",
    )
    db.add(tx)
    db.commit()
    db.refresh(tx)

    provider = get_provider()
    instructions = await provider.initiate(
        reference=tx.reference,
        amount_tzs=tx.amount_tzs,
        channel=tx.channel,
        payer_ref=tx.payer_ref,
        on_result=apply_result_bg,
    )
    return PaymentInitiateOut(
        transaction=TransactionOut.model_validate(tx), instructions=instructions
    )


@router.get("/{reference}", response_model=TransactionOut)
def get_payment(
    reference: str,
    db: DbSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    tx = db.query(Transaction).filter(Transaction.reference == reference).first()
    if tx is None or tx.user_id != user.id:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return tx


@router.post("/webhook")
def webhook(data: WebhookIn, db: DbSession = Depends(get_db)):
    """Called by the real payment provider to confirm a payment.

    In production, verify the provider's signature/secret here before trusting it.
    """
    tx = apply_result(db, data.reference, data.status, data.provider_ref)
    if tx is None:
        raise HTTPException(status_code=404, detail="Unknown reference")
    return {"ok": True, "reference": tx.reference, "status": tx.status}
