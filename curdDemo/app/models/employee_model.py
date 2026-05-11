import uuid

from sqlalchemy import Column, Integer, String, ForeignKey
from app.database import Base
from sqlalchemy.orm import relationship
from app.models.projects import employee_project


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    department = Column(String(100))
    designation = Column(String(100))
    uuid = Column(
    String,
    default=lambda: str(uuid.uuid4()),
    unique=True,
    index=True,
    nullable=False
)
    user = relationship("User", back_populates="employee")
    projects = relationship(
        "Project",
        secondary=employee_project,
        back_populates="employees"
    )