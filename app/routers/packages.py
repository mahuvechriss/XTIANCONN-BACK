from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DbSession

from ..database import get_db
from ..models import Package
from ..schemas import PackageOut, PackageUpdate
from ..security import require_admin

router = APIRouter(tags=["packages"])


@router.get("/packages", response_model=list[PackageOut])
def list_packages(db: DbSession = Depends(get_db)):
    return db.query(Package).filter(Package.active.is_(True)).all()


@router.get("/admin/packages", response_model=list[PackageOut])
def list_all_packages(db: DbSession = Depends(get_db), _=Depends(require_admin)):
    return db.query(Package).all()


@router.patch("/admin/packages/{package_id}", response_model=PackageOut)
def update_package(
    package_id: str,
    data: PackageUpdate,
    db: DbSession = Depends(get_db),
    _=Depends(require_admin),
):
    pkg = db.get(Package, package_id)
    if pkg is None:
        raise HTTPException(status_code=404, detail="Package not found")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(pkg, field, value)
    db.commit()
    db.refresh(pkg)
    return pkg
