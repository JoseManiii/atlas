from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.companies import CompanyRepository
from app.repositories.users import UserRepository
from app.schemas.user import UserCreate, UserUpdate


class UserService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.companies = CompanyRepository(db)
        self.users = UserRepository(db)

    def list_company_users(self, company_id: UUID) -> list[User]:
        self._ensure_company(company_id)
        return self.users.list_for_company(company_id)

    def get_user(self, user_id: UUID) -> User:
        user = self.users.get(user_id)
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        return user

    def get_company_user(self, company_id: UUID, user_id: UUID) -> User:
        self._ensure_company(company_id)
        user = self.users.get_for_company(company_id, user_id)
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        return user

    def create_user(self, user_in: UserCreate) -> User:
        self._ensure_company(user_in.company_id)
        try:
            return self.users.create(user_in.model_dump())
        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User email already exists",
            ) from exc

    def update_company_user(self, company_id: UUID, user_id: UUID, user_in: UserUpdate) -> User:
        user = self.get_company_user(company_id, user_id)
        data = user_in.model_dump(exclude_unset=True)
        if not data:
            return user

        try:
            return self.users.update(user, data)
        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User update conflicts with existing data",
            ) from exc

    def _ensure_company(self, company_id: UUID) -> None:
        if self.companies.get(company_id) is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
