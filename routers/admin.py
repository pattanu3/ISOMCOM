from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm,OAuth2PasswordBearer
from jose import jwt, JWTError

router = APIRouter()

from sqlalchemy.orm import Session
from database import get_db

from models.Technician import Technician
from models.RepairRequest import RepairRequest
from models.Quotation import Quotation
from models.QuotationItem import QuotationItem

from schemas.repair_request import RepairRequestUpdate
from schemas.technician import TechnicianResponse,TechnicianCreate
from schemas.quotation import QuotationCreate
from schemas.quotation_item import QuotationItemCreate

from utils.auth import verify_password, create_access_token
from services.line_service import push_update_notification
from services.repair_service import update_status
from utils.auth import get_password_hash 



oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")




# login token
def get_current_technician(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)):
    try:
        # 1. แกะ Token (ใช้ SECRET_KEY ตัวเดียวกับตอน Login)
        payload = jwt.decode(token, "YOUR_SUPER_SECRET_KEY", algorithms=["HS256"])
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401, detail="Token ไม่ถูกต้อง")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token หมดอายุหรือผิดพลาด")

    # 2. หาช่างใน DB จาก Email ที่อยู่ใน Token
    tech = db.query(Technician).filter(Technician.email == email).first()
    if tech is None:
        raise HTTPException(status_code=404, detail="ไม่พบข้อมูลช่าง")
    
    return tech # คืนค่าเป็น Object ของ Technician 


@router.get("/me")
def me(db: Session = Depends(get_db), current_tech: Technician = Depends(get_current_technician)):
    tech = db.query(Technician).filter(Technician.id == current_tech.id).first()
    return tech


router.get("/info")
def me(tect_id:int, db: Session = Depends(get_db)):
    return db.query(Technician).filter(Technician.id == tect_id).first()


# login 
@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # 1. ค้นหาช่างด้วย Email (ในที่นี้ OAuth2 ใช้ฟิลด์ชื่อ username)
    tech = db.query(Technician).filter(Technician.email == form_data.username).first()
    
    # 2. ตรวจสอบว่ามี User และรหัสผ่านถูกต้องไหม
    if not tech or not verify_password(form_data.password, tech.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email หรือ Password ไม่ถูกต้อง",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 3. สร้าง Access Token
    access_token = create_access_token(data={"sub": tech.email})
    return {"access_token": access_token, "token_type": "bearer"} # ส่ง token ไป



# logout
@router.post("/logout")
def logout():
    # ฝั่ง Frontend ให้ลบ Token ออกจาก LocalStorage/Cookies
    return {"message": "ออกจากระบบสำเร็จ"}



# register
@router.post("/register", response_model=TechnicianResponse)
def register_technician(tech_in: TechnicianCreate, db: Session = Depends(get_db)):
    # 1. ตรวจสอบว่า Email นี้ถูกใช้ไปหรือยัง
    existing_tech = db.query(Technician).filter(Technician.email == tech_in.email).first()
    if existing_tech:
        raise HTTPException(
            status_code=400, 
            detail="อีเมลนี้ถูกลงทะเบียนในระบบแล้ว"
        )
    
    # 2. แปลงรหัสผ่านเป็น Hash (รักษาความปลอดภัย)
    hashed_password = get_password_hash(tech_in.password)
    
    # 3. เตรียมข้อมูลบันทึก
    new_tech = Technician(
        email=tech_in.email,
        password=hashed_password, # เก็บตัวที่เข้ารหัสแล้ว
        displayName=tech_in.displayName,
        firstName=tech_in.firstName,
        lastName=tech_in.lastName,
        phoneNumber=tech_in.phoneNumber
    )
    
    # 4. บันทึกลง Database
    db.add(new_tech)
    db.commit()
    db.refresh(new_tech)
    
    return new_tech



# เรียกดู repairsRequest ทั้งหมดที่รับซ่อม
@router.get("/repairs")
def list_repairs(db: Session = Depends(get_db), current_tech: Technician = Depends(get_current_technician)):
   repairs_list = db.query(RepairRequest).filter(
                        RepairRequest.technicianID == current_tech.id,
                        RepairRequest.status != "Complete").all()
   return repairs_list
# def list_repairs(db: Session = Depends(get_db), current_tech: Technician = Depends(get_current_technician)):

# อัพเดทสถานะ repairsRequest
@router.put("/repair/update")
def update_repair(queueId: str, status: str, db: Session = Depends(get_db)):
    updata_repair = update_status(queueId,status,db)
    if updata_repair.lineUserId:
        try:
            push_update_notification(updata_repair.lineUserId,updata_repair.queueId, status)
        except:
            pass # ป้องกัน Error ถ้าส่ง LINE ไม่สำเร็จแต่ DB อัปเดตไปแล้ว
    return updata_repair
    

# ส่งใบเสนอราคา
@router.post("/quotation/create")
def create_quotation(obj_in: QuotationCreate, db: Session = Depends(get_db)):
    # 1. สร้างหัวเอกสาร Quotation
    new_quotation = Quotation(
        repairId=obj_in.repairId,
        totalPrice=obj_in.totalPrice,
        technicianNote=obj_in.technicianNote,
        status="PendingConfirmation"
    )
    db.add(new_quotation)
    db.flush() # flush เพื่อให้ได้ new_quotation.id มาใช้ก่อน commit

    # 2. วนลูปบันทึก QuotationItem ตามที่ส่งมา
    for item in obj_in.items:
        new_item = QuotationItem(
            quotationId=new_quotation.id, # เชื่อมโยงกับ ID ที่ได้จากข้อ 1
            productName=item.productName,
            quantity=item.quantity,
            price=item.price
        )
        db.add(new_item)

    try:
        db.commit()
        db.refresh(new_quotation)

        return {"message": "สร้างใบเสนอราคาสำเร็จ", "quotation_id": new_quotation.id}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))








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


# # รับงานซ่อม
# @router.put("/accept-repair")
# def technician_accept_repair(repair_id: int, repair_update: RepairRequestUpdate, current_tech: Technician = Depends(get_current_technician), db: Session = Depends(get_db)):

#     ## update status = RequestedAccept
#     ## update technicianID = technicianId
#     ## send message to lineUser
    
#     repair = db.query(RepairRequest).filter(RepairRequest.id == repair_id).first()

#     if not repair:
#         return None

#     update_data = repair_update.model_dump(exclude_unset=True)
#     for key, value in update_data.items():
#         setattr(repair, key, value)

#     # update technicianID = technicianId
#     # ตรวจสอบว่างานนี้เป็นของช่างคนนี้จริงไหม
#     if repair.technicianID != current_tech.id:
#         raise HTTPException(status_code=403, detail="ชื่อช่างไม่ตรงกับคำสั่งซ่อม")
#     repair.technicianID = current_tech.id

#     db.commit()
#     db.refresh(repair)

#     # ส่งแจ้งเตือนไปยัง LINE ของลูกค้าคนนั้น
#     if repair.lineUserId:
#         try:
#             push_update_notification(repair.lineUserId, "คำขอส่งซ่อมถูกตอบรับ")
#         except:
#             pass # ป้องกัน Error ถ้าส่ง LINE ไม่สำเร็จแต่ DB อัปเดตไปแล้ว

#     return repair