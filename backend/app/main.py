"""Entry point of the backend. Run with: uvicorn app.main:app --reload"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import atomicity, health, upload, analysis

from database import engine, Base
from models import Document, Requirement, Finding


app = FastAPI(title="SRS Requirement Analyzer")

Base.metadata.create_all(bind=engine)

# Allow the React (Vite) development server to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(upload.router)
app.include_router(atomicity.router)

from app.routers import ambiguity

app.include_router(ambiguity.router)

app.include_router(analysis.router)