from pydantic import BaseModel, ConfigDict, EmailStr
from typing import Optional


class TechnicianBase(BaseModel):
    displayName: Optional[str] = None
    firstName: Optional[str] = None
    lastName: Optional[str] = None
    phoneNumber: Optional[str] = None
    email: Optional[str] = None
    password : Optional[str] = None


class TechnicianCreate(TechnicianBase):
    email: EmailStr
    password: str
    displayName: str
    firstName: Optional[str] = None
    lastName: Optional[str] = None
    phoneNumber: Optional[str] = None


class TechnicianUpdate(TechnicianBase):
    pass


class TechnicianResponse(TechnicianBase):
    id: int
    email: EmailStr
    displayName: str

    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class TechnicianLogin(BaseModel):
    email: EmailStr
    password: str