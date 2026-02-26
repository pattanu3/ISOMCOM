from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from database import Base

class Customer(Base):
    __tablename__ = "Customer"
    id = Column(Integer, primary_key=True)
    lineUserId = Column(String, unique=True)
    displayName = Column(String)
    firstName = Column(String)
    lastName = Column(String)
    phoneNumber = Column(String)

    # เพิ่มบรรทัดนี้ เพื่อให้ตรงกับ back_populates ใน RepairRequest
    repair = relationship("RepairRequest", back_populates="customer")