from fastapi import FastAPI
from routers import line_webhook, repairs, admin, payment
from database import engine, Base
from fastapi.middleware.cors import CORSMiddleware
import models

# สั่งสร้างตารางทั้งหมดใน Neon (ถ้ายังไม่มี)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="LINE Repair System")

# ต้องมีส่วนนี้เพื่อให้ GitHub Pages ยิงข้อมูลเข้ามาได้
app.add_middleware(
    CORSMiddleware,
    # allow_origins=[
    #     "https://pattanu3.github.io",  # ใส่ URL ของ GitHub Pages ของคุณ
    #     "http://localhost:8000",        # สำหรับทดสอบในเครื่อง
    # ],
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# line webhook
app.include_router(line_webhook.router, prefix="/webhook")

# repairs order
app.include_router(repairs.router, prefix="/repairs")

# admin manage
app.include_router(admin.router, prefix="/admin")

# payment method
app.include_router(payment.router, prefix="/payment")
