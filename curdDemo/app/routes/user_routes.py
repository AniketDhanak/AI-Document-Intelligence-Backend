from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.schemas.user_schema import UserCreate, UserResponse
from app.crud import user_crud
from app.utils.response import error_response, success_response
router = APIRouter()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/users", )
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    try:
        new_user = user_crud.create_user(db, user.name, user.email)
        return success_response(data=UserResponse.model_validate(new_user), message="User created successfully")
    except Exception as e:
        print(f"Error creating user: {e}")
        return error_response(message="Error creating user", status_code=500, data=None)

@router.get("/users", )
def get_users(db: Session = Depends(get_db)):
    try:
        return success_response(data=[UserResponse.model_validate(user) for user in user_crud.get_users(db)], message="Users fetched successfully")
    except Exception as e:
        print(f"Error fetching users: {e}")
        return error_response(message="Error fetching users", status_code=500, data=None)

@router.get("/users/{uuid}", )
def get_user(uuid: str, db: Session = Depends(get_db)):
    try:
        user = user_crud.get_user(db, uuid)
        if not user:
            return error_response(message="User not found", status_code=404, data=None)
        return success_response(data=UserResponse.model_validate(user), message="User fetched successfully")
    except Exception as e:
        print(f"Error fetching user: {e}")
        return error_response(message="Error fetching user", status_code=500, data=None)

@router.put("/users/{uuid}")
def update_user(uuid: str, user: UserCreate, db: Session = Depends(get_db)):
    try:
        updated_user = user_crud.update_user(db, uuid, user.name, user.email)
        if not updated_user:
            return error_response(message="User not found", status_code=404, data=None)
        return success_response(data=UserResponse.model_validate(updated_user), message="User updated successfully")
    except Exception as e:
        print(f"Error updating user: {e}")
        return error_response(message="Error updating user", status_code=500, data=None)

@router.delete("/users/{uuid}")
def delete_user(uuid: str, db: Session = Depends(get_db)):
    try:
        if not user_crud.delete_user(db, uuid):
            return error_response(message="User not found", status_code=404, data=None)
        return success_response(message="User deleted successfully")
    except Exception as e:
        print(f"Error deleting user: {e}")
        return error_response(message="Error deleting user", status_code=500, data=None)