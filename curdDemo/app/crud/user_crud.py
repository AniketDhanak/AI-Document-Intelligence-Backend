from sqlalchemy.orm import Session
from app.models.user_model import User

def create_user(db: Session, name: str, email: str):
    new_user = User(name=name, email=email)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

def get_users(db: Session):
    try:
        result =  db.query(User).all()
        print(f"Fetched users: {result}")
        return result
    except Exception as e:
        print(f"Error fetching users: {e}")
        return []

def get_user(db: Session, uuid: str):
    return db.query(User).filter(User.uuid == uuid).first()

def update_user(db: Session, uuid: str, name: str, email: str):
    user = get_user(db, uuid)
    if user:
        user.name = name
        user.email = email
        db.commit()
        return user
    return None

def delete_user(db: Session, uuid: str):
    user = get_user(db, uuid)
    if user:
        db.delete(user)
        db.commit()
        return True
    return False