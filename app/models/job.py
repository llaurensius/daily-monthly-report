from sqlalchemy import Column, String, Integer, DateTime
from app.db.database import Base
from datetime import datetime

class JobHistory(Base):
    __tablename__ = "job_history"

    id = Column(String, primary_key=True, index=True)
    type = Column(String, index=True)
    target_device = Column(String)
    requested_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)
    status = Column(String, default="queued")
    output_filename = Column(String, nullable=True)
    error_message = Column(String, nullable=True)
