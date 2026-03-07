from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session,joinedload
from models.RepairRequest import RepairRequest
from models.Quotation import Quotation
from models.Technician import Technician
from schemas.repair_request import RepairRequestCreate, RepairRequestUpdate, RepairRequestResponse
from schemas.quotation import QuotationItemResponse,QuotationWithItemsResponse
from database import get_db

from services.repair_service import create_repair, get_repair_by_lineid
from services.line_service import push_message

router = APIRouter()

# แจ้งซ่อม / ติดตามสถานะ


# CREATE: สร้างรายการแจ้งซ่อม
@router.post("/create", response_model=RepairRequestCreate)
def create_repair_request( repair: RepairRequestCreate, db: Session = Depends(get_db)): # ใช้ Depends เพื่อดึง DB Session 

    # สร้าง คำขอซ่อม และบันทึกลง DB
    repair = create_repair(repair,db)

    # แจ้งข้อความไปหา ผู้ใช้ line
    message = "ทางร้านได้รับข้อมูลการซ่อมเรียบร้อยแล้ว\n"+ f"เลขคิวของคุณคือ {repair.queueId}\n"+"สามารถ ดูสถานะงานได้ทีปุมด้านล่าง ได้เลยครับ" 
    push_message(repair.lineUserId, message)

    return repair


# READ ONE: ดึงข้อมูลการแจ้งซ่อมรายบุคคล
@router.get("/myrepair", response_model=RepairRequestCreate)
def get_repair_request(lineId: str, db: Session = Depends(get_db) ):
    repair = get_repair_by_lineid(lineId,db)
    return repair


@router.get("/track")
def get_repair_tracking(line_user_id: str, db: Session = Depends(get_db)):
    # ค้นหางานซ่อมล่าสุดของลูกค้ารายนี้
    repair = db.query(RepairRequest)\
        .filter(RepairRequest.lineUserId == line_user_id)\
        .filter(RepairRequest.status != "ลูกค้ากดรับเครื่องแล้ว")\
        .order_by(RepairRequest.createdAt.desc())\
        .options(joinedload(RepairRequest.technician))\
        .first()
    if not repair:
        raise HTTPException(status_code=404, detail="ไม่พบข้อมูลแจ้งซ่อม")
    
    return repair


# READ ALL Repairs
@router.get("/all")
def get_repair_requests( db: Session = Depends(get_db)):
    repairs = db.query(RepairRequest).options(
        joinedload(RepairRequest.technician)
    ).all()
    return repairs


# ลูกค้าดูใบเสนอราคา
@router.get("/quotations", response_model=QuotationWithItemsResponse)
def get_quotation(repair_id: int, db: Session = Depends(get_db)):
    # ค้นหาใบเสนอราคาพร้อมโหลด items ของมันออกมาด้วย
    quotation = db.query(Quotation).options(
        joinedload(Quotation.repair),
        joinedload(Quotation.items) 
    ).filter(
        Quotation.repairId == repair_id).first()

    if not quotation:
        raise HTTPException(status_code=404, detail="ไม่พบใบเสนอราคา")
        
    return quotation


# ยืนยันใบเสนอราคา
@router.get("/quotations/accept", response_model=QuotationItemResponse)
def get_quotation(quotations_id: int, status: str, db: Session = Depends(get_db)):
    # ค้นหาใบเสนอราคาพร้อมโหลด items ของมันออกมาด้วย
    quotation = db.query(Quotation).filter(Quotation.id == quotations_id).first()
    if not quotation:
        raise HTTPException(status_code=404, detail="ไม่พบใบเสนอราคา")   
    # เปลี่ยน status ของ Quotation
    if (status == "accept"):
        quotation.status = "รอการจ่ายเงิน"
    else:
        quotation.status = "ถูกปฏิเสธ"
    db.commit()
    db.refresh(quotation)

    # เปลี่ยน status ของ RepairRequest
    repair  = db.query(RepairRequest).filter(RepairRequest.id == quotation.repairId).first()
    if (status == "accept"):
        repair.status = "รอการจ่ายเงิน"
    else:
        repair.status = "ส่งใบเสนอราคา"
    repair.status = status
    db.commit()
    db.refresh(repair)
    return quotation


# จ่ายเงิน
@router.get("/quotations/pay")
def get_quotation(quotations_id: int, db: Session = Depends(get_db)):
    # ค้นหาใบเสนอราคาพร้อมโหลด items ของมันออกมาด้วย
    quotation = db.query(Quotation).filter(Quotation.id == quotations_id).first()
    if not quotation:
        raise HTTPException(status_code=404, detail="ไม่พบใบเสนอราคา")   
    quotation.status = "จ่ายเงินแล้ว"
    db.commit()
    db.refresh(quotation)
    repair  = db.query(RepairRequest).filter(RepairRequest.id == quotation.repairId).first()
    repair.status = "จ่ายเงินแล้ว"
    db.commit()
    db.refresh(repair)
    return quotation





# # CREATE
# @router.post("/create")
# def create_repair_request(db: Session, repair: RepairRequestCreate):
#     db_obj = RepairRequest(**repair.model_dump())
#     db.add(db_obj)
#     db.commit()
#     db.refresh(db_obj)
#     return db_obj

# # READ ONE
# @router.get("/myrepair")
# def get_repair_request(db: Session, repair_id: int):
#     return db.query(RepairRequest).filter(RepairRequest.id == repair_id).first()



# # READ ALL
# def get_repair_requests(db: Session):
#     return db.query(RepairRequest).all()


# # UPDATE
# def update_repair_request(
#     db: Session,
#     repair_id: int,
#     repair_update: RepairRequestUpdate
# ):
#     db_obj = db.query(RepairRequest).filter(RepairRequest.id == repair_id).first()

#     if not db_obj:
#         return None

#     update_data = repair_update.model_dump(exclude_unset=True)

#     for key, value in update_data.items():
#         setattr(db_obj, key, value)

#     db.commit()
#     db.refresh(db_obj)
#     return db_obj


# # DELETE
# def delete_repair_request(db: Session, repair_id: int):
#     db_obj = db.query(RepairRequest).filter(RepairRequest.id == repair_id).first()

#     if not db_obj:
#         return None

#     db.delete(db_obj)
#     db.commit()
#     return db_obj