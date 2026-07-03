from collections.abc import Sequence
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import Base


class BaseRepository:
    def __init__(self, db: Session, model: type[Base]) -> None:
        self.db = db
        self.model = model

    def get(self, entity_id: UUID) -> Base | None:
        return self.db.get(self.model, entity_id)

    def list_for_company(self, company_id: UUID) -> Sequence[Base]:
        statement = select(self.model).where(self.model.company_id == company_id)
        return list(self.db.scalars(statement))

    def create(self, data: dict[str, object]) -> Any:
        entity = self.model(**data)
        self.db.add(entity)
        self.db.flush()
        return entity

    def update(self, entity: Base, data: dict[str, object]) -> Base:
        for field, value in data.items():
            setattr(entity, field, value)
        self.db.flush()
        return entity
