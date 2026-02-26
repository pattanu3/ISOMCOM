from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import date


class RepairRequestBase(BaseModel):
    queueId: str
    lineUserId: str
    technicianID: Optional[int] = None
    deviceType: str
    problemType: str
    problemDetail: Optional[str] = None
    deliveryDate: Optional[date] = None
    pickupDate: Optional[date] = None
    address: Optional[str] = None
    status: Optional[str] = "คำขอส่งซ่อม"

    fullName : Optional[str] = None
    phoneNumber : Optional[str] = None


class RepairRequestCreate(RepairRequestBase):
    pass


class RepairRequestUpdate(BaseModel):
    technicianID: Optional[int] = None
    status: Optional[str] = None
    pickupDate: Optional[date] = None
    deliveryDate: Optional[date] = None


class RepairRequestResponse(RepairRequestBase):
    id: int
    createdAt: date
    updatedAt: date

    model_config = ConfigDict(from_attributes=True)
