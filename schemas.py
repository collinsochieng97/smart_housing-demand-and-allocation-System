from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ApplicationResponse(BaseModel):
    id: int
    user_id: int
    house_id: int
    status: str
    remarks: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True  # ✅ for SQLAlchemy (important)


class UpdateStatusRequest(BaseModel):
    status: str
    remarks: Optional[str] = None