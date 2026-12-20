"""Моделі даних сервісу."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field, model_validator


class ItemStatus(str, Enum):
    new = "new"
    in_progress = "in_progress"
    done = "done"


class ItemCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = ""
    status: ItemStatus = ItemStatus.new


class ItemUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    status: ItemStatus | None = None

    @model_validator(mode="after")
    def reject_nulls(self) -> "ItemUpdate":
        # None тут означає «поле не передали». Явний null у запиті затер би назву
        # чи статус, а POST таке ніколи не пропускає.
        nulls = sorted(name for name in self.model_fields_set if getattr(self, name) is None)
        if nulls:
            raise ValueError(f"поля не можуть бути null: {', '.join(nulls)}")
        return self


class Item(ItemCreate):
    id: int
    created_at: datetime
