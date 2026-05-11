from typing import Optional

from pydantic import BaseModel

class EmployeeCreate(BaseModel):
    user_id: int
    department: str
    designation: str


class EmployeeResponse(BaseModel):
    id: int
    user_id: Optional[int] = None    
    department: str
    designation: str
    uuid: Optional[str] = None

    class Config:
        from_attributes = True   
        