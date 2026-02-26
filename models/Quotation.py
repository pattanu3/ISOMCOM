from sqlalchemy import Column, Integer, String, ForeignKey, Float, Date
from datetime import date
from sqlalchemy.orm import relationship
from database import Base

class Quotation(Base):
    __tablename__ = "Quotation"
    id = Column(Integer, primary_key=True)
    repairId = Column(Integer, ForeignKey("RepairRequest.id"))
    totalPrice = Column(Float)
    technicianNote = Column(String)
    status = Column(String, default="PendingConfirmation")
    createdAt = Column(Date, default=date.today)

    repair = relationship("RepairRequest", back_populates="quotation")
    
    items = relationship("QuotationItem", back_populates="quotation")

# status PendingConfirmation, PendingPayment, Settled, Success , Rejected 