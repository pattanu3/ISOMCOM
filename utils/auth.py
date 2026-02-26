from datetime import datetime, timedelta
from jose import jwt
from passlib.context import CryptContext

# ตั้งค่าสำหรับการเข้ารหัส
SECRET_KEY = "YOUR_SUPER_SECRET_KEY" # เปลี่ยนเป็นรหัสลับของคุณ
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 480 # Token อายุ 8 ชั่วโมง

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# def verify_admin(token: str):
#     # JWT verification
#     pass
