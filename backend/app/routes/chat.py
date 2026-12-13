from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas

router = APIRouter(prefix="/chat", tags=["AI Assistant"])

@router.post("")
def ask_question(payload: schemas.ChatQuestion, db: Session = Depends(get_db)):
    # This is a safe retrieval-only placeholder, not a connected AI model.
    # Later: retrieve verified service records, then send only those records
    # plus the question to an AI provider from the backend.
    services = db.query(models.Service).filter(
        models.Service.municipality_id == payload.municipality_id,
        models.Service.verified == True
    )
    if payload.ward_id is not None:
        services = services.filter(
            (models.Service.ward_id == payload.ward_id) |
            (models.Service.ward_id == None)
        )
    matches = [s for s in services.all()
               if any(word.lower() in (s.title + " " + s.description).lower()
                      for word in payload.question.split() if len(word) > 3)]
    if not matches:
        return {
            "answer": "I could not find a verified answer in the available ward records. Please contact the ward office to confirm.",
            "sources": []
        }
    return {
        "answer": "I found these verified service records. Please check the source and contact the ward office if anything is unclear.",
        "sources": [{"title": s.title, "description": s.description,
                    "required_documents": s.required_documents, "fee": s.fee,
                    "source": s.source} for s in matches[:5]]
    }
