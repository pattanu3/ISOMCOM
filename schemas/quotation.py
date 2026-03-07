from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from datetime import date
from .quotation_item import QuotationItemResponse, QuotationItemCreate
from .repair_request import RepairRequestBase


class QuotationBase(BaseModel):
    repairId: int
    totalPrice: float
    technicianNote: Optional[str] = None
    status: Optional[str] = "PendingConfirmation"


class QuotationCreate(BaseModel):
    repairId: int
    totalPrice: float
    technicianNote: Optional[str] = None
    items: List[QuotationItemCreate]


class QuotationResponse(QuotationBase):
    id: int
    createdAt: date
    items: List[QuotationItemResponse] 

    model_config = ConfigDict(from_attributes=True)

class QuotationWithItemsResponse(BaseModel):
    id: int
    repairId: int
    totalPrice: float
    technicianNote: Optional[str]
    status: str
    # ✅ เพิ่มฟิลด์นี้เพื่อให้ส่งรายการลูกออกไปใน JSON
    items: List[QuotationItemResponse] 
    repair: RepairRequestBase
    class Config:
        from_attributes = True