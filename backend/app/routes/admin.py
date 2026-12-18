
from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from ..database import get_db
from .. import models, schemas
from ..permissions import check_tenant_access


router = APIRouter(prefix="/admin", tags=["Administration"])


# ==========================================
# 1. DEVELOPMENT IDENTITY
# ==========================================

# IMPORTANT:
# Replace header-based identity with real authentication
# before deploying Ward Sewa.

def identity(
    x_role: str = Header(default=""),
    x_municipality_id: int | None = Header(default=None),
    x_ward_id: int | None = Header(default=None)
):
    return {
        "role": x_role,
        "municipality_id": x_municipality_id,
        "ward_id": x_ward_id
    }


def require_admin(user: dict):
    if user["role"] not in {
        "platform_owner",
        "municipality_admin",
        "ward_admin",
        "ward_staff"
    }:
        raise HTTPException(
            status_code=403,
            detail="Administrator access required."
        )


def get_scoped_records(query, model, user):
    """Limit records to the administrator's assigned area."""

    role = user["role"]

    if role == "platform_owner":
        return query

    if role == "municipality_admin":
        if user["municipality_id"] is None:
            raise HTTPException(403, "Municipality assignment required.")

        return query.filter(
            model.municipality_id == user["municipality_id"]
        )

    if role in {"ward_admin", "ward_staff"}:
        if user["municipality_id"] is None or user["ward_id"] is None:
            raise HTTPException(403, "Ward assignment required.")

        return query.filter(
            model.municipality_id == user["municipality_id"],
            model.ward_id == user["ward_id"]
        )

    raise HTTPException(403, "Access denied.")


def validate_ward(db, municipality_id, ward_id):
    """Ensure a ward belongs to the selected municipality."""

    if ward_id is None:
        return

    ward = db.query(models.Ward).filter(
        models.Ward.id == ward_id,
        models.Ward.municipality_id == municipality_id
    ).first()

    if not ward:
        raise HTTPException(
            status_code=400,
            detail="Selected ward does not belong to this municipality."
        )


def save_record(db, item):
    try:
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Database conflict. Check for duplicate or invalid data."
        )

    except Exception:
        db.rollback()
        raise


# ==========================================
# 2. MUNICIPALITY MANAGEMENT
# ==========================================

@router.post("/municipalities", status_code=201)
def create_municipality(
    payload: schemas.MunicipalityCreate,
    db: Session = Depends(get_db),
    user: dict = Depends(identity)
):
    if user["role"] != "platform_owner":
        raise HTTPException(
            status_code=403,
            detail="Platform owner role required."
        )

    item = models.Municipality(name=payload.name)

    return save_record(db, item)


@router.get("/municipalities")
def list_municipalities(
    db: Session = Depends(get_db),
    user: dict = Depends(identity)
):
    if user["role"] == "platform_owner":
        return db.query(models.Municipality).all()

    if user["role"] not in {
        "municipality_admin", "ward_admin", "ward_staff"
    }:
        raise HTTPException(403, "Administrator access required.")

    municipality_id = user["municipality_id"]

    if municipality_id is None:
        raise HTTPException(403, "Municipality assignment required.")

    return db.query(models.Municipality).filter(
        models.Municipality.id == municipality_id
    ).all()


# ==========================================
# 3. WARD MANAGEMENT
# ==========================================

@router.post("/wards", status_code=201)
def create_ward(
    payload: schemas.WardCreate,
    db: Session = Depends(get_db),
    user: dict = Depends(identity)
):
    if user["role"] not in {
        "platform_owner", "municipality_admin"
    }:
        raise HTTPException(403, "Not allowed to create wards.")

    municipality = db.query(models.Municipality).filter(
        models.Municipality.id == payload.municipality_id
    ).first()

    if not municipality:
        raise HTTPException(404, "Municipality not found.")

    if user["role"] == "municipality_admin":
        if user["municipality_id"] != payload.municipality_id:
            raise HTTPException(403, "Municipality access denied.")

    item = models.Ward(**payload.model_dump())

    return save_record(db, item)


@router.get("/wards")
def list_wards(
    municipality_id: int | None = None,
    db: Session = Depends(get_db),
    user: dict = Depends(identity)
):
    require_admin(user)

    query = db.query(models.Ward)

    query = get_scoped_records(query, models.Ward, user)

    if municipality_id is not None:
        query = query.filter(
            models.Ward.municipality_id == municipality_id
        )

    return query.order_by(models.Ward.ward_number).all()


# ==========================================
# 4. SERVICE MANAGEMENT
# ==========================================

@router.post("/services", status_code=201)
def create_service(
    payload: schemas.ServiceCreate,
    db: Session = Depends(get_db),
    user: dict = Depends(identity)
):
    require_admin(user)

    municipality = db.query(models.Municipality).filter(
        models.Municipality.id == payload.municipality_id
    ).first()

    if not municipality:
        raise HTTPException(404, "Municipality not found.")

    validate_ward(
        db,
        payload.municipality_id,
        payload.ward_id
    )

    check_tenant_access(
        user["role"],
        user["municipality_id"],
        user["ward_id"],
        payload.municipality_id,
        payload.ward_id
    )

    item = models.Service(
        **payload.model_dump(),
        verified=False
    )

    return save_record(db, item)


@router.get("/services")
def list_admin_services(
    db: Session = Depends(get_db),
    user: dict = Depends(identity)
):
    require_admin(user)

    query = db.query(models.Service)

    query = get_scoped_records(query, models.Service, user)

    return query.order_by(
        models.Service.updated_at.desc()
    ).all()


@router.post("/services/{service_id}/verify")
def verify_service(
    service_id: int,
    db: Session = Depends(get_db),
    user: dict = Depends(identity)
):
    if user["role"] not in {
        "platform_owner", "municipality_admin", "ward_admin"
    }:
        raise HTTPException(
            403,
            "Only an authorized administrator can verify services."
        )

    item = db.query(models.Service).filter(
        models.Service.id == service_id
    ).first()

    if not item:
        raise HTTPException(404, "Service not found.")

    check_tenant_access(
        user["role"],
        user["municipality_id"],
        user["ward_id"],
        item.municipality_id,
        item.ward_id
    )

    item.verified = True
    db.commit()
    db.refresh(item)

    return {
        "message": "Service verified.",
        "service_id": item.id,
        "verified": item.verified
    }


@router.delete("/services/{service_id}")
def delete_service(
    service_id: int,
    db: Session = Depends(get_db),
    user: dict = Depends(identity)
):
    if user["role"] not in {
        "platform_owner", "municipality_admin"
    }:
        raise HTTPException(403, "Not allowed to delete services.")

    item = db.query(models.Service).filter(
        models.Service.id == service_id
    ).first()

    if not item:
        raise HTTPException(404, "Service not found.")

    check_tenant_access(
        user["role"],
        user["municipality_id"],
        user["ward_id"],
        item.municipality_id,
        item.ward_id
    )

    db.delete(item)
    db.commit()

    return {"message": "Service deleted successfully."}


# ==========================================
# 5. NOTICE MANAGEMENT
# ==========================================

@router.post("/notices", status_code=201)
def create_notice(
    payload: schemas.NoticeCreate,
    db: Session = Depends(get_db),
    user: dict = Depends(identity)
):
    require_admin(user)

    municipality = db.query(models.Municipality).filter(
        models.Municipality.id == payload.municipality_id
    ).first()

    if not municipality:
        raise HTTPException(404, "Municipality not found.")

    validate_ward(
        db,
        payload.municipality_id,
        payload.ward_id
    )

    check_tenant_access(
        user["role"],
        user["municipality_id"],
        user["ward_id"],
        payload.municipality_id,
        payload.ward_id
    )

    item = models.Notice(
        **payload.model_dump(),
        published=False
    )

    return save_record(db, item)


@router.get("/notices")
def list_admin_notices(
    db: Session = Depends(get_db),
    user: dict = Depends(identity)
):
    require_admin(user)

    query = db.query(models.Notice)

    query = get_scoped_records(query, models.Notice, user)

    return query.order_by(
        models.Notice.created_at.desc()
    ).all()


@router.post("/notices/{notice_id}/publish")
def publish_notice(
    notice_id: int,
    db: Session = Depends(get_db),
    user: dict = Depends(identity)
):
    if user["role"] not in {
        "platform_owner", "municipality_admin", "ward_admin"
    }:
        raise HTTPException(
            403,
            "Only an authorized administrator can publish notices."
        )

    item = db.query(models.Notice).filter(
        models.Notice.id == notice_id
    ).first()

    if not item:
        raise HTTPException(404, "Notice not found.")

    check_tenant_access(
        user["role"],
        user["municipality_id"],
        user["ward_id"],
        item.municipality_id,
        item.ward_id
    )

    item.published = True
    db.commit()
    db.refresh(item)

    return {
        "message": "Notice published successfully.",
        "notice_id": item.id,
        "published": item.published
    }


@router.delete("/notices/{notice_id}")
def delete_notice(
    notice_id: int,
    db: Session = Depends(get_db),
    user: dict = Depends(identity)
):
    if user["role"] not in {
        "platform_owner", "municipality_admin"
    }:
        raise HTTPException(403, "Not allowed to delete notices.")

    item = db.query(models.Notice).filter(
        models.Notice.id == notice_id
    ).first()

    if not item:
        raise HTTPException(404, "Notice not found.")

    check_tenant_access(
        user["role"],
        user["municipality_id"],
        user["ward_id"],
        item.municipality_id,
        item.ward_id
    )

    db.delete(item)
    db.commit()

    return {"message": "Notice deleted successfully."}
