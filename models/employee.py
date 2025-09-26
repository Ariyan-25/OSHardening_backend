from sqlalchemy import Column, Integer, String
from db.db_connection import Base

class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    department = Column(String, nullable=True)
    os = Column(String, nullable=True)  # e.g., "Windows 10" or "Ubuntu 20.04"
