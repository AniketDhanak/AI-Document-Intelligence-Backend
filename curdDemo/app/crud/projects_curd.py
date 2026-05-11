from app.models.employee_model import Employee
from app.models.projects import Project
from app.schemas.projects_schema import EmployeeeWithProjectResponse
from sqlalchemy.orm import Session
from app.models.user_model import User
from sqlalchemy.orm import joinedload



def assign_employee_to_project(db: Session, employee_id: int, project_id: int):
    try:
        emp = db.query(Employee).filter(Employee.id == employee_id).first()
        proj = db.query(Project).filter(Project.id == project_id).first()

        if not emp or not proj:
            return {"message": "Employee or Project not found"}

        checkDuplicate = (
            db.query(Employee)
            .join(Employee.projects)
            .filter(Employee.id == employee_id, Project.id == project_id)
            .first()
        )

        if checkDuplicate:
            return {"message": "Employee already assigned to project"}

        emp.projects.append(proj)
        db.commit()

        return {"data": emp}

    except Exception as e:
        db.rollback()
        print(f"Error assigning employee to project: {e}")
        return {"message": "Internal server error"}

def createProject(db: Session, name: str, description: str):
    new_project = Project(name=name, description=description)
    db.add(new_project)
    db.commit()
    db.refresh(new_project)
    return new_project    

def getProjects(db: Session, page: int, limit: int):
    try:
        offset = (page - 1) * limit

        query = db.query(Project)

        total = query.count()

        projects = (
            query
            .order_by(Project.id.desc())   # latest first
            .offset(offset)
            .limit(limit)
            .all()
        )

        return projects, total

    except Exception as e:
        print(f"Error fetching projects: {e}")
        return [], 0
    
    
        
def getProject(db: Session, project_id: int):
    return db.query(Project).filter(Project.id == project_id).first()


def getProjectEmployees(db: Session, uuid: str):
    try:
        project = db.query(Project).filter(Project.uuid == uuid).first()
            
        if not project:
            print(f"Project with UUID {uuid} not found.")
            return None

        employees = project.employees
        print(f"Fetched {len(employees)} employees for Project UUID {uuid}.")
        result = []
        for emp in employees:
            result.append(
                EmployeeeWithProjectResponse(
                    id=emp.id,
                    user_id=emp.user_id,
                    uuid=emp.uuid,
                    name=emp.user.name if emp.user else None,
                    email=emp.user.email if emp.user else None,
                    department=emp.department,
                    designation=emp.designation,
                )
            )

        print(f"Fetched {len(result)} employees for Project ID {uuid}.")
        return result
    except Exception as e:
        print(f"Error fetching employees for project: {e}")
        return None
    
    
def getEmployeeProjects(db: Session, uuid: str):
    try:
        employee = db.query(Employee).filter(Employee.uuid == uuid).first()
        if not employee:
            print(f"Employee with UUID {uuid} not found.")
            return None
        projects = employee.projects
        print(f"Fetched {len(projects)} projects for Employee UUID {uuid}.")
        return projects
    except Exception as e:
        print(f"Error fetching projects for employee: {e}")
        return None    

def updateProject(db: Session, uuid: str, name: str, description: str):
    project = db.query(Project).filter(Project.uuid == uuid).first()
    if not project:
        print(f"Project with UUID {uuid} not found.")
        return None
    project.name = name
    project.description = description
    db.commit()
    db.refresh(project)
    return project
