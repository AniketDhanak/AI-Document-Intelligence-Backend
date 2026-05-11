from fastapi import FastAPI

from app.routes import dashboard, document
from app.database import Base, engine
from fastapi.staticfiles import StaticFiles
from app.routes import auth
from fastapi.middleware.cors import CORSMiddleware



# create tables

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Document Intelligence API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(document.router)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.include_router(auth.router)
app.include_router(dashboard.router)