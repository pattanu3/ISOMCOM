from sqlalchemy import Column, Integer, String, ForeignKey, Date
from datetime import date 
from sqlalchemy.orm import relationship
from database import Base

class RepairRequest(Base):
    __tablename__ = "RepairRequest"
    id = Column(Integer, primary_key=True)
    queueId = Column(String)
    lineUserId = Column(String, ForeignKey("Customer.lineUserId"))
    technicianID = Column(Integer, ForeignKey("Technician.id"), nullable=True)

    deviceType = Column(String)
    problemType = Column(String)
    problemDetail = Column(String)

    deliveryDate = Column(Date)
    pickupDate = Column(Date) 

    address = Column(String)

    createdAt = Column(Date, default=date.today)
    updatedAt = Column(Date, default=date.today)

    status = Column(String, default="คำขอส่งซ่อม")

    ## เพิ่ม colume
    fullName = Column(String, nullable=True) 
    phoneNumber = Column(String, nullable=True) 

    # ใช้ชื่อ Class เป็น String "..." เพื่อเลี่ยง Circular Import
    customer = relationship("Customer", back_populates="repair")
    technician = relationship("Technician", back_populates="repair")
    quotation = relationship("Quotation", back_populates="repair")
    payment = relationship("Payment", back_populates="repair")
    

# status = (RepairRequested , RequestedAccept, PickupInProgress , 
# DeviceCollected, ArrivedAtShop , PendingInspection , InDiagnostics , QuotationSent , PaymentConfirmed, Repairing ,RepairCompleted, OutForDelivery , Complete)
