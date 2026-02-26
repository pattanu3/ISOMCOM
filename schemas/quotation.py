from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from datetime import date
from .quotation_item import QuotationItemResponse, QuotationItemCreate


class QuotationBase(BaseModel):
    repairId: int
    totalPrice: float
    technicianNote: Optional[str] = None
    status: Optional[str] = "PendingConfirmation"


class QuotationCreate(BaseModel):
    repairId: int
    technicianNote: Optional[str] = None
    items: List[QuotationItemCreate]


class QuotationResponse(QuotationBase):
    id: int
    createdAt: date
    items: List[QuotationItemResponse] = []

    model_config = ConfigDict(from_attributes=True)
