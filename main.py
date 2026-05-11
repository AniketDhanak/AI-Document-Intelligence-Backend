from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Hello Aniket 🚀"}


@app.get("/users")
def get_users():
    return ["Aniket", "Rahul", "Amit"]



class User(BaseModel):
    name: str
    age: int

@app.post("/create-user")
def create_user(user: User):
    return {"message": f"User {user.name} created"}