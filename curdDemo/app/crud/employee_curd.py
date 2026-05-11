import uuid

from app.models.employee_model import Employee
from app.models.projects import Project
from app.schemas.user_schema import EmployeeUserUpdate
from sqlalchemy.orm import Session
from app.models.user_model import User



def create_employee(db: Session, user_id: int, department: str, designation: str):
    existing = db.query(Employee).filter(Employee.user_id == user_id).first()
    checkUserExist = db.query(User).filter(User.id == user_id).first()

    if existing:
        print(f"Employee with user_id {user_id} already exists.")
        return None
    
    if not checkUserExist:
        print(f"User with id {user_id} does not exist.")
        return {"error": f"User with id {user_id} does not exist."}
    
    new_employee = Employee(user_id=user_id, department=department, designation=designation)
    db.add(new_employee)
    db.commit()
    db.refresh(new_employee)
    return new_employee

def get_employees(db: Session, order: str = "desc"):
    try:
        
        if order == "desc":
                empList = db.query(Employee).order_by(Employee.id.desc()).all()
        else:
                empList = db.query(Employee).order_by(Employee.id.asc()).all()

        print(f"Fetched {len(empList)} employees from the database.")
        return empList
    except Exception as e:
        print(f"Error fetching employees: {e}")
        return []
    

def get_employee(db: Session, uuid: str):
    try:
        emp = db.query(Employee).filter(Employee.uuid == uuid).first()
        print(f"Employee fetched for uuid {uuid}: {emp}")
        if emp is None:
            print(f"Employee with uuid {uuid} not found.")
            return None
        return emp
    except Exception as e:
        print(f"Error fetching employee: {e}")
        return None
    
# def get_employee(db: Session, employee_id: int):
#     return db.query(Employee).filter(Employee.id == employee_id).first()

def update_employee(db: Session, uuid: str, new_user_id: int, department: str, designation: str):
    try:
        emp = db.query(Employee).filter(Employee.uuid == uuid).first()
        print(f"Employee fetched for update with uuid {uuid}: {emp}")
        if not emp:
            return None

        emp.user_id = new_user_id   
        emp.department = department
        emp.designation = designation

        db.commit()
        db.refresh(emp)

        return emp
    except Exception as e:
        db.rollback()
        print(f"Error updating employee: {e}")
        return None

def delete_employee(db: Session, uuid: str):
    employee = get_employee(db, uuid)
    if employee:
        db.delete(employee)
        db.commit()
        return True
    return False

def get_employee_with_user(db: Session, uuid: str):
    try:
        
        emp = db.query(Employee).filter(Employee.uuid == uuid).first()
        
        print(f"Employee fetched for uuid-CURD {uuid}: {emp}")
        if emp is None:
            print(f"Employee with uuid {uuid} not found.")
            return None
        
        
        emp =  (
        db.query(Employee)
        .join(User, Employee.user_id == User.id)
        .filter(Employee.uuid == uuid)
        .first())
        print(f"Employee fetched for uuid {uuid}: {emp}")
    
        if emp is None:
            print(f"Employee with uuid {uuid} not found.")
            return None
        return emp
    
        
    except Exception as e:
        print(f"Error fetching employee with user details: {e}")
        return None
    
def update_employee_with_user(db: Session, uuid: str, data: EmployeeUserUpdate):
    try:
        emp = db.query(Employee).filter(Employee.uuid == uuid).first()

        if not emp:
            return None

        # 🔹 Update Employee fields
        emp.department = data.employee.department
        emp.designation = data.employee.designation

        # 🔹 Update User fields (via relationship)
        emp.user.name = data.user.name
        emp.user.email = data.user.email

        db.commit()
        db.refresh(emp)

        return emp

    except Exception as e:
        db.rollback()
        print("Error updating:", e)
        return None        


    