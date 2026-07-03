from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.company import Company
from app.services.domain_foundation import DomainFoundationService


def seed_demo_data(db: Session) -> dict[str, object]:
    existing_company = db.scalar(
        select(Company).where(Company.name == "Atlas Demo Distribution")
    )
    if existing_company is not None:
        return {"company": existing_company, "created": False}

    seeded = DomainFoundationService(db).seed_demo_company()
    seeded["created"] = True
    return seeded


def main() -> None:
    db = SessionLocal()
    try:
        result = seed_demo_data(db)
        company = result["company"]
        print(f"Seeded demo data for company: {company.name}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
