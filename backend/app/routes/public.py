from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models

router = APIRouter()

@router.get("/municipalities")
def list_municipalities(db: Session = Depends(get_db)):
    return db.query(models.Municipality).all()

@router.get("/wards")
def list_wards(municipality_id: int, db: Session = Depends(get_db)):
    return db.query(models.Ward).filter(
        models.Ward.municipality_id == municipality_id
    ).all()

@router.get("/services")
def list_services(municipality_id: int, ward_id: int | None = None,
                  db: Session = Depends(get_db)):
    query = db.query(models.Service).filter(
        models.Service.municipality_id == municipality_id,
        models.Service.verified == True
    )
    if ward_id is not None:
        query = query.filter((models.Service.ward_id == ward_id) |
                             (models.Service.ward_id == None))
    return query.all()

@router.get("/notices")
def list_notices(municipality_id: int, ward_id: int | None = None,
                 db: Session = Depends(get_db)):
    query = db.query(models.Notice).filter(
        models.Notice.municipality_id == municipality_id,
        models.Notice.published == True
    )
    if ward_id is not None:
        query = query.filter((models.Notice.ward_id == ward_id) |
                             (models.Notice.ward_id == None))
    return query.order_by(models.Notice.id.desc()).all()
