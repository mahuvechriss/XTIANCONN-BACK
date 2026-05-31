from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DbSession

from ..database import get_db
from ..models import Hotspot
from ..schemas import HotspotOut, HotspotUpdate
from ..security import require_admin

router = APIRouter(tags=["hotspots"])


@router.get("/hotspots", response_model=list[HotspotOut])
def list_hotspots(db: DbSession = Depends(get_db)):
    return db.query(Hotspot).all()


@router.patch("/admin/hotspots/{hotspot_id}", response_model=HotspotOut)
def update_hotspot(
    hotspot_id: str,
    data: HotspotUpdate,
    db: DbSession = Depends(get_db),
    _=Depends(require_admin),
):
    hs = db.get(Hotspot, hotspot_id)
    if hs is None:
        raise HTTPException(status_code=404, detail="Hotspot not found")
    hs.radius_meters = data.radius_meters
    db.commit()
    db.refresh(hs)
    return hs
