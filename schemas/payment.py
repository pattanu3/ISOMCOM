from pydantic import BaseModel, ConfigDict
from typing import Optional


class PaymentBase(BaseModel):
    repairId: int
    amount: float
    status: str


class PaymentCreate(PaymentBase):
    pass


class PaymentUpdate(BaseModel):
    status: Optional[str] = None


class PaymentResponse(PaymentBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
