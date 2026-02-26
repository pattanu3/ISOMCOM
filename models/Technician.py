from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from database import Base

class Technician(Base):
    __tablename__ = "Technician"
    id = Column(Integer, primary_key=True)
    displayName = Column(String)
    firstName = Column(String)
    lastName = Column(String)
    phoneNumber = Column(String)
    email = Column(String)
    password = Column(String)

    # เพิ่มเพื่อให้ตรงกับ back_populates="technician" ใน RepairRequest
    repair = relationship("RepairRequest", back_populates="technician")