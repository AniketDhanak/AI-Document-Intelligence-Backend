from app.schemas.projects_schema import EmployeeProjectAssociationResponse
from app.schemas.user_schema import EmployeeUserUpdate, EmployeeWithUserResponse
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.schemas.employee_schema import EmployeeCreate, EmployeeResponse
from app.crud import employee_curd
from app.utils.response import error_response, success_response

from app.schemas.base_response import BaseResponse
from fastapi import Query


router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/employees")
def create_employee(
    employee: EmployeeCreate,
    db: Session = Depends(get_db)):
    
    try:
        emp = employee_curd.create_employee(db, employee.user_id, employee.department, employee.designation)
        if emp is None:
             return error_response(message="Employee already exists", status_code=400, data=None)
        
        if emp.get("error"):
            return error_response(message=emp["error"], status_code=400, data=None) 
         
        emp_response = EmployeeResponse.model_validate(emp)
        return success_response(data=emp_response, message="Employee created successfully")
    except Exception as e:
        print(f"Error creating employee: {e}")
        return error_response(message="Error creating employee", status_code=500, data=None)    
    



@router.get("/employees", )
def get_employees(db: Session = Depends(get_db), order: str = Query("desc"),):
    # empList =  employee_curd.get_employees(db)
    try:
        empList =  employee_curd.get_employees(db, order=order)
        
        emp_response = [EmployeeResponse.model_validate(emp) for emp in empList]

        print(f"Fetched-routes {len(empList)} employees from the database.")
        print(f"Type of employee {type(emp_response)}")
        return success_response(data=emp_response, message="Employees fetched successfully")
        # return empList
    except Exception as e:
        print(f"Error fetching employees: {e}")
        empList = []
        return error_response(message="Error fetching employees", status_code=500, data = empList)
    

@router.get("/employees/{uuid}", response_model=BaseResponse)
def get_employee(uuid: str, db: Session = Depends(get_db)):  
    try:
        emp =  employee_curd.get_employee(db, uuid)
        if emp:
            emp_response = EmployeeResponse.model_validate(emp)
            return success_response(data=emp_response, message="Employee fetched successfully")
        else:
            return error_response(message="Employee not found", status_code=404, data=None)
    except Exception as e:
        print(f"Error fetching employee: {e}")
        return error_response(message="Error fetching employee", status_code=500, data=None)

@router.put("/employees/{uuid}", )
def update_employee(uuid: str, employee: EmployeeCreate, db: Session = Depends(get_db)):
    try:
        print(f"Updating employee with uuid {uuid} using data: {employee}")
        emp =  employee_curd.update_employee(db, uuid, employee.user_id, employee.department, employee.designation)
        print(f"Employee after update attempt: {emp}")
        if emp:
            emp_response = EmployeeResponse.model_validate(emp)
            return success_response(data=emp_response, message="Employee updated successfully")
        else:
            return error_response(message="Employee not found", status_code=404, data=None)
    except Exception as e:
        print(f"Error updating employee: {e}")
        return error_response(message="Error updating employee", status_code=500, data=None)    
    


@router.delete("/employees/{uuid}")
def delete_employee(uuid: str, db: Session = Depends(get_db)):
    emp =  employee_curd.delete_employee(db, uuid)
    return success_response(data=emp, message="Employee deleted successfully")



@router.get("/employee_details/{uuid}", response_model=BaseResponse)
def employee_details(uuid: str, db: Session = Depends(get_db)):
    try:
        emp = employee_curd.get_employee_with_user(db, uuid)
        if emp:
            emp_response = EmployeeWithUserResponse.model_validate(emp)
            return success_response(data=emp_response, message="Employee details fetched successfully")
        else:
            return error_response(message="Employee not found", status_code=404, data=None)
    except Exception as e:
        print(f"Error fetching employee details: {e}")
        return error_response(message="Error fetching employee details", status_code=500, data=None)

@router.put("/employees_update/{uuid}", response_model=BaseResponse)
def update_employee(
    uuid: str,
    payload: EmployeeUserUpdate,
    db: Session = Depends(get_db)   
):
    emp = employee_curd.update_employee_with_user(db, uuid, payload)

    if not emp:
        return error_response(message="Employee not found", status_code=404)

    return success_response(
        data=EmployeeWithUserResponse.model_validate(emp),
        message="Employee updated successfully"
    )    
    
