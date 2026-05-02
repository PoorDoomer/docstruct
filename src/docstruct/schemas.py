from __future__ import annotations

from datetime import date
from pydantic import BaseModel, Field


class LineItem(BaseModel):
    description: str
    quantity: float = Field(gt=0)
    unit_price: float = Field(ge=0)
    total: float = Field(ge=0)


class Invoice(BaseModel):
    vendor: str
    amount: float = Field(ge=0)
    date: date
    currency: str = "EUR"
    line_items: list[LineItem]
    confidence: float = Field(ge=0, le=1)


SCHEMAS = {"invoice": Invoice}
