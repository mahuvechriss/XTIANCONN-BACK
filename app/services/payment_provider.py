"""Payment provider abstraction.

`sandbox` mimics a mobile-money STK push: it returns immediately with a
"pending" state and asynchronously confirms (success/failure) after a short
delay, then calls the confirmation callback - exactly how a real provider
(Selcom, ZenoPay, M-Pesa Daraja) calls your webhook.

To go live, implement `initiate()` for the real provider and have the
provider POST to /payments/webhook. No other code needs to change.
"""
import asyncio
import random
from collections.abc import Awaitable, Callable

from ..config import settings

# channels that always succeed instantly (card/voucher are confirmed inline)
INSTANT_CHANNELS = {"card", "voucher"}


class PaymentProvider:
    name = "base"

    async def initiate(
        self,
        reference: str,
        amount_tzs: int,
        channel: str,
        payer_ref: str,
        on_result: Callable[[str, str, str | None], Awaitable[None]],
    ) -> str:
        raise NotImplementedError


class SandboxProvider(PaymentProvider):
    name = "sandbox"

    async def initiate(self, reference, amount_tzs, channel, payer_ref, on_result):
        provider_ref = f"SBX-{random.randint(100000, 999999)}"

        async def _confirm():
            # mobile money: short delay + ~88% success; card/voucher: instant success
            if channel in INSTANT_CHANNELS:
                await on_result(reference, "success", provider_ref)
                return
            await asyncio.sleep(4)
            ok = random.random() < 0.88
            await on_result(reference, "success" if ok else "failed", provider_ref)

        asyncio.create_task(_confirm())

        if channel in INSTANT_CHANNELS:
            return f"Processing {channel} payment..."
        return (
            f"A payment request was sent to {payer_ref or 'your phone'}. "
            "Enter your mobile-money PIN to approve."
        )


def get_provider() -> PaymentProvider:
    # Real providers plug in here, e.g.:
    #   if settings.PAYMENT_PROVIDER == "selcom": return SelcomProvider(...)
    #   if settings.PAYMENT_PROVIDER == "zenopay": return ZenoPayProvider(...)
    _ = settings.PAYMENT_PROVIDER
    return SandboxProvider()
