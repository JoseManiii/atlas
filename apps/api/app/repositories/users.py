from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_for_company(self, company_id: UUID) -> list[User]:
        statement = (
            select(User)
            .where(User.company_id == company_id)
            .order_by(User.last_name, User.first_name)
        )
        return list(self.db.scalars(statement))

    def get(self, user_id: UUID) -> User | None:
        return self.db.get(User, user_id)

    def get_for_company(self, company_id: UUID, user_id: UUID) -> User | None:
        statement = select(User).where(User.company_id == company_id, User.id == user_id)
        return self.db.scalar(statement)

    def create(self, data: dict[str, object]) -> User:
        user = User(**data)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def update(self, user: User, data: dict[str, object]) -> User:
        for field, value in data.items():
            setattr(user, field, value)
        self.db.commit()
        self.db.refresh(user)
        return user
