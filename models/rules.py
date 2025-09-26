from sqlalchemy import Column, Integer, String, DateTime, JSON
from sqlalchemy.sql import func
from db.db_connection import Base

class Rulebook(Base):
    __tablename__ = "rulebooks"

    id = Column(Integer, primary_key=True, index=True)
    version = Column(Integer, nullable=False)
    content = Column(JSON, nullable=False)  # stores full rulebook JSON
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    hash = Column(String, nullable=True)  # optional: chain integrity
