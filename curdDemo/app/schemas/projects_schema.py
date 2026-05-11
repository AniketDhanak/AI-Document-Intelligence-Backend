from typing import Optional

from pydantic import BaseModel


class ProjectCreate(BaseModel):
    name: str
    description: str
    
class ProjectResponse(BaseModel):
    id: int
    name: str
    description: str
    uuid: Optional[str] = None

    class Config:
        from_attributes = True    

class EmployeeProjectAssociation(BaseModel):
    employee_id: int
    project_id: int
    

class EmployeeProjectAssociationResponse(BaseModel):
    employee_id: int
    project_id: int
    project_name: Optional[str] = None
    project_description: Optional[str] = None

    class Config:
        from_attributes = True
        

class EmployeeeWithProjectResponse(BaseModel):
    id: int
    user_id: int
    uuid: Optional[str] = None
    name: Optional[str] = None
    email: Optional[str] = None
    department: Optional[str] = None
    designation: Optional[str] = None   
    # projects: list[ProjectResponse]

    class Config:
        from_attributes = True        
    

        