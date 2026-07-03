from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserRead
from app.services.users import UserService

router = APIRouter(prefix="/users", tags=["users"])
me_router = APIRouter(tags=["users"])


@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(user_in: UserCreate, db: Annotated[Session, Depends(get_db)]) -> User:
    return UserService(db).create_user(user_in)


@me_router.get("/me", response_model=UserRead)
def get_me(
    db: Annotated[Session, Depends(get_db)],
    user_id: Annotated[UUID | None, Header(alias="X-User-Id")] = None,
) -> User:
    if user_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing user context")

    return UserService(db).get_user(user_id)
