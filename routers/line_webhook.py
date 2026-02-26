from fastapi import APIRouter, Request, Header, HTTPException, Depends, HTTPException
from services.line_service import handle_event
from database import get_db

from sqlalchemy.orm import Session
from models.Customer import Customer
from schemas.customer import CustomerCreate

from models.RepairRequest import RepairRequest


router = APIRouter()


@router.post("/")
async def line_webhook(request: Request, x_line_signature: str = Header(None)):
    if x_line_signature is None:
        raise HTTPException(status_code=400, detail="Missing Signature")
    
    # # ดึง body เป็น byte string เพื่อใช้ตรวจสอบ Signature
    body = await request.body()
    body_str = body.decode("utf-8")
    
    try:
         # ส่งทั้ง body และ signature ไปให้ service จัดการ
        handle_event(body_str, x_line_signature)
    except Exception as e:
        # ถ้าพังที่ Signature ให้ส่ง 400
        print(f"Error: {e}")
        return {"status": "error", "message": str(e)} # หรือ return 200 ไปเลยเพื่อตัดรำคาญ LINE
    
    # ต้องส่ง 200 OK เสมอถ้า Signature ผ่าน
    return "OK"


@router.post("/create", response_model=CustomerCreate)
async def create(
    customer: CustomerCreate, 
    db: Session = Depends(get_db) # ใช้ Depends เพื่อดึง DB Session 
):
    db_obj = Customer(**customer.model_dump())
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj



@router.get("/myrequest")
def get_repair_request(data: dict, db: Session = Depends(get_db)):

    lineId = data.get("lineUserId")
    repair_data = db.query(RepairRequest).filter(
            RepairRequest.lineUserId == lineId, 
            RepairRequest.status != "Complete"
        ).first()

    # กรณีไม่พบข้อมูล ควรส่ง 404 กลับไปให้ Postman
    if not repair_data:
        raise HTTPException(status_code=404, detail="ไม่พบข้อมูลการซ่อม")
        
    return repair_data


