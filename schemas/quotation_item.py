from pydantic import BaseModel, ConfigDict


class QuotationItemBase(BaseModel):
    productName: str
    quantity: int
    price: float


class QuotationItemCreate(QuotationItemBase):
    pass


class QuotationItemResponse(QuotationItemBase):
    seqNo: int
    quotationId: int

    model_config = ConfigDict(from_attributes=True)
