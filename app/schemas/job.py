from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class JobHistoryBase(BaseModel):
    id: str
    type: str
    target_device: str
    status: str

class JobHistoryCreate(JobHistoryBase):
    requested_at: Optional[datetime] = None

class JobHistoryResponse(JobHistoryBase):
    requested_at: datetime
    started_at: Optional[datetime]
    finished_at: Optional[datetime]
    output_filename: Optional[str]
    error_message: Optional[str]

    class Config:
        orm_mode = True
