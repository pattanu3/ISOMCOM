from sqlalchemy import Column, Integer, String, ForeignKey, Float
from database import Base
from sqlalchemy.orm import relationship

class QuotationItem(Base):
    __tablename__ = "QuotationItem"
    seqNo = Column(Integer, primary_key=True)
    quotationId = Column(Integer, ForeignKey("Quotation.id"))
    productName = Column(String)
    quantity = Column(Integer)
    price = Column(Float)

    # แก้จาก "item" เป็น "items" ให้ตรงกับความหมายและความสัมพันธ์ใน Quotation
    quotation = relationship("Quotation", back_populates="items")