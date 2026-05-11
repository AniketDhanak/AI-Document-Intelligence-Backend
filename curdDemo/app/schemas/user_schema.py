from typing import Optional

from pydantic import BaseModel

class UserCreate(BaseModel):
    name: str
    email: str

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    uuid: Optional[str] = None

    class Config:
        from_attributes = True
        
        
class EmployeeWithUserResponse(BaseModel):
    id: int
    uuid: str
    department: str
    designation: str
    user: UserResponse   

    class Config:
        from_attributes = True        
        


class UserUpdate(BaseModel):
    name: str
    email: str


class EmployeeUpdate(BaseModel):
    department: str
    designation: str


class EmployeeUserUpdate(BaseModel):
    user: UserUpdate
    employee: EmployeeUpdate        