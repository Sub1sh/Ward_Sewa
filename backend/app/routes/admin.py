from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas
from ..permissions import check_tenant_access

router = APIRouter(prefix="/admin", tags=["Admin"])

def identity(x_role: str = Header(default=""),
             x_municipality_id: int | None = Header(default=None),
             x_ward_id: int | None = Header(default=None)):
    return {"role": x_role, "municipality_id": x_municipality_id, "ward_id": x_ward_id}

@router.post("/municipalities")
def create_municipality(payload: schemas.MunicipalityCreate,
                        db: Session = Depends(get_db),
                        user: dict = Depends(identity)):
    if user["role"] != "platform_owner":
        raise HTTPException(status_code=403, detail="Platform owner role required.")
    item = models.Municipality(name=payload.name)
    db.add(item); db.commit(); db.refresh(item)
    return item

@router.post("/wards")
def create_ward(payload: schemas.WardCreate, db: Session = Depends(get_db),
                user: dict = Depends(identity)):
    if user["role"] not in {"platform_owner", "municipality_admin"}:
        raise HTTPException(status_code=403, detail="Not allowed.")
    if user["role"] == "municipality_admin" and user["municipality_id"] != payload.municipality_id:
        raise HTTPException(status_code=403, detail="Municipality access denied.")
    item = models.Ward(**payload.model_dump())
    db.add(item); db.commit(); db.refresh(item)
    return item

@router.post("/services")
def create_service(payload: schemas.ServiceCreate, db: Session = Depends(get_db),
                   user: dict = Depends(identity)):
    check_tenant_access(user["role"], user["municipality_id"], user["ward_id"],
                        payload.municipality_id, payload.ward_id)
    item = models.Service(**payload.model_dump(), verified=False)
    db.add(item); db.commit(); db.refresh(item)
    return item

@router.post("/services/{service_id}/verify")
def verify_service(service_id: int, db: Session = Depends(get_db),
                   user: dict = Depends(identity)):
    item = db.query(models.Service).filter(models.Service.id == service_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Service not found.")
    if user["role"] not in {"municipality_admin", "ward_admin"}:
        raise HTTPException(status_code=403, detail="Only an authorized admin can verify.")
    check_tenant_access(user["role"], user["municipality_id"], user["ward_id"],
                        item.municipality_id, item.ward_id)
    item.verified = True
    db.commit()
    return {"message": "Service marked as verified. Confirm the source before publishing."}

@router.post("/notices")
def create_notice(payload: schemas.NoticeCreate, db: Session = Depends(get_db),
                  user: dict = Depends(identity)):
    check_tenant_access(user["role"], user["municipality_id"], user["ward_id"],
                        payload.municipality_id, payload.ward_id)
    item = models.Notice(**payload.model_dump(), published=False)
    db.add(item); db.commit(); db.refresh(item)
    return item

@router.post("/notices/{notice_id}/publish")
def publish_notice(notice_id: int, db: Session = Depends(get_db),
                   user: dict = Depends(identity)):
    item = db.query(models.Notice).filter(models.Notice.id == notice_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Notice not found.")
    if user["role"] not in {"municipality_admin", "ward_admin"}:
        raise HTTPException(status_code=403, detail="Only an authorized admin can publish.")
    check_tenant_access(user["role"], user["municipality_id"], user["ward_id"],
                        item.municipality_id, item.ward_id)
    item.published = True
    db.commit()
    return {"message": "Notice published."}
