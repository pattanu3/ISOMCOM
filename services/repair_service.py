from models.RepairRequest import RepairRequest
from fastapi import Depends, HTTPException
from database import get_db
from sqlalchemy.orm import Session
from models.Technician import Technician
from sqlalchemy import func


from schemas.repair_request import RepairRequestUpdate,RepairRequestCreate

def create_repair(repair:RepairRequestCreate, db: Session = Depends(get_db)):
    # save to database

    # ค้นหาช่างที่ได้รับมอบหมายงานน้อยที่สุด
    best_tech = db.query(Technician).outerjoin(
        RepairRequest, Technician.id == RepairRequest.technicianID
    ).group_by(
        Technician.id
    ).order_by(
        func.count(RepairRequest.id).asc() # เรียงจากจำนวนงานน้อยไปมาก
    ).first()

    # ส้รางแถว repair
    new_repair = RepairRequest(
        **repair.model_dump(),
        technicianID = best_tech.id if best_tech else None, # มอบหมายงานให้ช่างที่ว่าง
        status = "RepairRequested"
    )   # ใช้ model_dump() เพื่อแปลง Pydantic เป็น Dict แล้วแตกค่าเข้า Model 
    db.add(new_repair)
    db.commit()
    db.refresh(new_repair)
    return  new_repair



def get_repair_by_lineid(lineId: str, db: Session = Depends(get_db)):
    repair_data = db.query(RepairRequest).filter(
            RepairRequest.lineUserId == lineId, 
            RepairRequest.status != "Complete"
    ).first()
    
    # กรณีไม่พบข้อมูล ควรส่ง 404 กลับไปให้ Postman
    if not repair_data:
        raise HTTPException(status_code=404, detail="ไม่พบข้อมูลการซ่อม")
    return repair_data



def update_status(repair_id, status, db: Session = Depends(get_db)):
    repair = db.query(RepairRequest).filter(RepairRequest.id == repair_id).first()
    if not repair:
        return None
    repair.status = status
    db.commit()
    db.refresh(repair)
    return repair








# # # UPDATE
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