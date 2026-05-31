from sqlalchemy.orm import Session as DbSession

from .config import settings
from .models import Hotspot, Package, User
from .security import hash_pin
from .utils import normalize_phone

PACKAGES = [
    dict(id="p_hour", name="1 Hour Pass", tagline="Quick browsing", kind="time",
         price_tzs=500, duration_minutes=60, data_mb=0, speed_mbps=10, popular=False),
    dict(id="p_day", name="Day Pass", tagline="24h unlimited", kind="time",
         price_tzs=1500, duration_minutes=1440, data_mb=0, speed_mbps=15, popular=True),
    dict(id="p_2gb", name="2 GB Bundle", tagline="Valid 7 days", kind="data",
         price_tzs=2000, duration_minutes=10080, data_mb=2048, speed_mbps=20, popular=False),
    dict(id="p_week", name="Weekly", tagline="7 days unlimited", kind="time",
         price_tzs=7000, duration_minutes=10080, data_mb=0, speed_mbps=20, popular=True),
    dict(id="p_month", name="Monthly", tagline="30 days unlimited", kind="time",
         price_tzs=25000, duration_minutes=43200, data_mb=0, speed_mbps=30, popular=False),
]

HOTSPOTS = [
    dict(id="hs_main", name="Xtian Connect - Main", lat=-6.7924, lng=39.2083, radius_meters=150),
    dict(id="hs_campus", name="Xtian Connect - Campus", lat=-6.8100, lng=39.2800, radius_meters=120),
]


def seed(db: DbSession) -> None:
    for p in PACKAGES:
        if db.get(Package, p["id"]) is None:
            db.add(Package(**p))
    for h in HOTSPOTS:
        if db.get(Hotspot, h["id"]) is None:
            db.add(Hotspot(**h))

    admin_phone = normalize_phone(settings.ADMIN_PHONE)
    has_admin = db.query(User).filter(User.is_admin.is_(True)).first()
    if has_admin is None:
        db.add(
            User(
                name="Administrator",
                phone=admin_phone,
                pin_hash=hash_pin(settings.ADMIN_PIN),
                email="admin@xtianconnect.co.tz",
                is_admin=True,
            )
        )
    db.commit()
