from sqlalchemy import Column, Integer, String 
from app.database import Base
from sqlalchemy.orm import relationship
import uuid
from app.models.employee_model import Employee   



class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(
    String,
    default=lambda: str(uuid.uuid4()),
    unique=True,
    index=True,
    nullable=False
)
    name = Column(String(50))
    email = Column(String(100))
    
    employee = relationship("Employee", back_populates="user")