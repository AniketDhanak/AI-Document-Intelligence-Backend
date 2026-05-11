from fastapi import FastAPI
from app.database import Base, engine
from app.routes import project_routes, user_routes
from app.routes import employee_routes


app = FastAPI()

# Create tables
Base.metadata.create_all(bind=engine)

# Include routes
app.include_router(user_routes.router)
app.include_router(employee_routes.router)
app.include_router(project_routes.router)