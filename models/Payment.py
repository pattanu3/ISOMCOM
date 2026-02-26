from sqlalchemy import Column, Integer, String, ForeignKey, Float
from database import Base
from sqlalchemy.orm import relationship

class Payment(Base):
    __tablename__ = "Payment"
    id = Column(Integer, primary_key=True)
    repairId = Column(Integer, ForeignKey("RepairRequest.id"))
    amount = Column(Float)
    status = Column(String)

    # ตรวจสอบให้แน่ใจว่า back_populates="payment" ตรงกับชื่อตัวแปรใน RepairRequest
    repair = relationship("RepairRequest", back_populates="payment")
    