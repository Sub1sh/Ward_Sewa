
from app.database import Base, engine, SessionLocal
from app import models


def seed_database():
    # Create database tables
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        # Check whether demo data already exists
        existing_municipality = db.query(
            models.Municipality
        ).first()

        if existing_municipality:
            print("Database already contains records.")
            print("No demo data inserted.")
            return

        # Create demo municipality
        municipality = models.Municipality(
            name="Demo Municipality — Not Official"
        )

        db.add(municipality)
        db.flush()

        # Create demo ward
        ward = models.Ward(
            municipality_id=municipality.id,
            ward_number=1,
            name="Demo Ward 1"
        )

        db.add(ward)
        db.flush()

        # Create demo service
        service = models.Service(
            municipality_id=municipality.id,
            ward_id=ward.id,
            title="Birth Registration — DEMO ONLY",
            description=(
                "Sample birth registration information. "
                "Replace with officially verified information."
            ),
            required_documents=(
                "Confirm the current required documents "
                "with the ward office."
            ),
            fee="Confirm the current official fee.",
            source="Not yet verified",
            verified=False
        )

        # Create demo notice
        notice = models.Notice(
            municipality_id=municipality.id,
            ward_id=ward.id,
            title="Demo Notice — Not Official",
            body=(
                "This is a sample notice for testing. "
                "It has not been approved for public distribution."
            ),
            published=False
        )

        db.add_all([service, notice])
        db.commit()

        print("Demo data created successfully!")
        print("Municipality: Demo Municipality")
        print("Ward: Demo Ward 1")
        print("Service: Unverified")
        print("Notice: Unpublished")

    except Exception as error:
        db.rollback()
        print(f"Database seeding failed: {error}")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
