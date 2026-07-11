from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict
from datetime import datetime

# --- Auth ---
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True

# --- Coffee Shops ---
class ShopBase(BaseModel):
    name: str
    address: Optional[str] = None
    lat: float
    lon: float
    city: Optional[str] = None
    country: Optional[str] = None
    website: Optional[str] = None
    phone: Optional[str] = None
    description: Optional[str] = None
    working_hours: Optional[Dict[str, str]] = None

class ShopCreate(ShopBase):
    pass

class ShopUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    city: Optional[str] = None
    country: Optional[str] = None
    website: Optional[str] = None
    phone: Optional[str] = None
    description: Optional[str] = None
    working_hours: Optional[Dict[str, str]] = None

class ShopOut(ShopBase):
    id: int
    avg_rating: float
    created_at: datetime
    created_by: int

    class Config:
        from_attributes = True

# --- Reviews ---
class ReviewCreate(BaseModel):
    rating: int  # 1-5
    comment: Optional[str] = None

class ReviewOut(BaseModel):
    id: int
    shop_id: int
    user_id: int
    rating: int
    comment: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True