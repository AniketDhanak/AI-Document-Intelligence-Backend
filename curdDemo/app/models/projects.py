import uuid

from sqlalchemy import Column, Integer, String, ForeignKey, Table
from app.database import Base
from sqlalchemy.orm import relationship



employee_project = Table(
    "employee_project",
    Base.metadata,
    Column("employee_id", ForeignKey("employees.id"), primary_key=True),
    Column("project_id", ForeignKey("projects.id"), primary_key=True),
)


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True)
    uuid = Column(
    String,
    default=lambda: str(uuid.uuid4()),
    unique=True,
    index=True,
    nullable=False
)
    name = Column(String(50))
    description = Column(String(50))
    employees = relationship(
        "Employee",
        secondary=employee_project,
        back_populates="projects"
    )