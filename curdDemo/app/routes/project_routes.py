from app.schemas.projects_schema import EmployeeProjectAssociation, EmployeeProjectAssociationResponse, EmployeeeWithProjectResponse, ProjectCreate, ProjectResponse
from app.schemas.user_schema import EmployeeWithUserResponse
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.schemas.employee_schema import EmployeeCreate, EmployeeResponse
from app.crud import projects_curd
from app.utils.response import error_response, success_response, success_response_pagination

from app.schemas.base_response import BaseResponse
from fastapi import Query


router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
@router.post("/projects")
def create_project(
    project: ProjectCreate,
    db: Session = Depends(get_db)):
    
    try:
        emp = projects_curd.createProject(db, project.name, project.description)
        if emp is None:
             return error_response(message="Employee or Project not found", status_code=404, data=None)
        emp_response = ProjectResponse.model_validate(emp)
        project_response = ProjectResponse.model_validate(emp_response).model_dump()

        
        return success_response_pagination(data=project_response)
    except Exception as e:
        print(f"Error creating project: {e}")
        return error_response(message="Error creating project", status_code=500, data=None)        


@router.get("/projects", response_model=BaseResponse[list[ProjectResponse]])
def get_projects(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    try:
        projects, total = projects_curd.getProjects(db, page, limit)

        project_responses = [
    ProjectResponse.model_validate(project).model_dump()
    for project in projects
]

        return success_response_pagination(
            data=project_responses,
            message="Projects fetched successfully",
            meta={
                "page": page,
                "limit": limit,
                "total": total,
                "pages": (total + limit - 1) // limit
            }
        )

    except Exception as e:
        print(f"Error fetching projects: {e}")
        return error_response(message="Error fetching projects", status_code=500)


@router.post("/assign-employee-to-project")
def assign_employee_to_project(
    employee: EmployeeProjectAssociation,
    db: Session = Depends(get_db)):
    
    try:
        emp = projects_curd.assign_employee_to_project(db, employee.employee_id, employee.project_id)
        if emp is None:
            return error_response(message="Employee or Project not found", status_code=404, data=None)
        
        if emp.get("message"):
            return error_response(message=emp["message"], status_code=400, data=None)
        
        
        emp_response = EmployeeProjectAssociationResponse(
            employee_id=employee.employee_id,
            project_id=employee.project_id
        )
        print(f"Employee assigned to project successfully: {emp_response.model_dump()}")
        return success_response(data=emp_response, message="Employee assigned to project successfully")
    except Exception as e:
        print(f"Error assigning employee to project: {e}")
        return error_response(message="Error assigning employee to project", status_code=500, data=None)        

@router.get("/projects/{uuid}/employees", )
def get_project_employees(
    uuid: str ,
    db: Session = Depends(get_db)):
    
    try:
        employees = projects_curd.getProjectEmployees(db, uuid)
        if employees is None:
            return error_response(message="Project not found", status_code=404, data=None)
        
        employee_responses = [EmployeeeWithProjectResponse.model_validate(employee) for employee in employees]
        
        return success_response(data=employee_responses, message="Employees fetched successfully")
    except Exception as e:
        print(f"Error fetching employees for project: {e}")
        return error_response(message="Error fetching employees for project", status_code=500, data=None)    


@router.get("/employees/{uuid}/projects", response_model=BaseResponse[list[ProjectResponse]])
def get_employee_projects(
    uuid: str,
    db: Session = Depends(get_db)):
    
    try:
        projects = projects_curd.getEmployeeProjects(db, uuid)
        if projects is None:
            return error_response(message="Employee not found", status_code=404, data=None)
        
        project_responses = [ProjectResponse.model_validate(project) for project in projects]
        return success_response(data=project_responses, message="Projects fetched successfully")
    except Exception as e:
        print(f"Error fetching projects for employee: {e}")
        return error_response(message="Error fetching projects for employee", status_code=500, data=None)    
    
    
@router.put("/projects/{uuid}")
def updateProject(
    uuid: str,
    project: ProjectCreate,
    db: Session = Depends(get_db)):
    
    try:
        emp = projects_curd.updateProject(db, uuid, project.name, project.description)
        if emp is None:
             return error_response(message="Project not found", status_code=404, data=None)
        emp_response = ProjectResponse.model_validate(emp)
        return success_response(data=emp_response, message="Project updated successfully")
    except Exception as e:
        print(f"Error updating project: {e}")
        return error_response(message="Error updating project", status_code=500, data=None)
    
    