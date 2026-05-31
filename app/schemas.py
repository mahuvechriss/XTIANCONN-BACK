from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    phone: str
    email: str | None = None
    is_admin: bool
    created_at: datetime


class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    phone: str = Field(min_length=9, max_length=20)
    pin: str = Field(min_length=4, max_length=12)
    email: str | None = None


class LoginIn(BaseModel):
    phone: str
    pin: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class PackageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    tagline: str
    kind: str
    price_tzs: int
    duration_minutes: int
    data_mb: int
    speed_mbps: int
    popular: bool
    active: bool


class PackageUpdate(BaseModel):
    name: str | None = None
    tagline: str | None = None
    price_tzs: int | None = None
    duration_minutes: int | None = None
    data_mb: int | None = None
    speed_mbps: int | None = None
    popular: bool | None = None
    active: bool | None = None


class HotspotOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    lat: float
    lng: float
    radius_meters: float


class HotspotUpdate(BaseModel):
    radius_meters: float = Field(gt=0, le=5000)


class PaymentInitiateIn(BaseModel):
    package_id: str
    channel: str  # mpesa|airtel|tigo|card|voucher
    payer_ref: str = ""  # phone paying, or voucher code


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    reference: str
    package_id: str
    package_name: str
    amount_tzs: int
    channel: str
    status: str
    provider_ref: str | None = None
    created_at: datetime


class PaymentInitiateOut(BaseModel):
    transaction: TransactionOut
    instructions: str


class WebhookIn(BaseModel):
    reference: str
    status: str  # success|failed
    provider_ref: str | None = None


class SessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    package_id: str
    package_name: str
    started_at: datetime
    expires_at: datetime | None = None
    total_data_mb: int
    used_data_mb: float
    speed_mbps: int
    active: bool


class AdminStats(BaseModel):
    users: int
    transactions: int
    revenue_tzs: int
    active_sessions: int
