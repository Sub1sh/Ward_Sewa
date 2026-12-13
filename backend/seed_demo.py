from app.database import Base, engine, SessionLocal
from app import models

Base.metadata.create_all(bind=engine)
db = SessionLocal()

if not db.query(models.Municipality).first():
    municipality = models.Municipality(name="Demo Municipality — replace with verified name")
    db.add(municipality); db.commit(); db.refresh(municipality)
    ward = models.Ward(municipality_id=municipality.id, ward_number=1, name="Demo Ward 1")
    db.add(ward); db.commit(); db.refresh(ward)
    db.add(models.Service(
        municipality_id=municipality.id, ward_id=ward.id,
        title="Birth Registration — DEMO ONLY",
        description="This is placeholder text. Replace it with the officially verified process.",
        required_documents="Verify the current official list with the ward office.",
        fee="Confirm current fee with the ward office.",
        source="Not yet verified", verified=False
    ))
    db.add(models.Notice(
        municipality_id=municipality.id, ward_id=ward.id,
        title="Demo notice — not official",
        body="Replace this sample with an approved public notice.", published=False
    ))
    db.commit()
    print("Demo municipality and ward created. Sample content is unpublished/unverified.")
else:
    print("Database already contains records; no changes made.")
db.close()
