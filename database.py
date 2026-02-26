from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from config import DATABASE_URL


engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False,bind=engine) # สร้าง SessionLocal สำหรับสร้าง Database Session

Base = declarative_base() #สร้าง Base Class สำหรับ Model

def get_db():
    db = SessionLocal()
    try:
        yield db # ส่ง session ไปให้ API ทำงาน
    finally:
        db.close() # ปิด session เมื่อ API ทำงานเสร็จ (ไม่ว่าจะสำเร็จหรือ Error)
