from fastapi import FastAPI

from app.routes.document_routes import router as document_router
from app.services.database_service import DatabaseService


app = FastAPI(
    title="AI Document Intelligence Platform",
    version="1.0.0"
)


@app.on_event("startup")
def startup_event():
    DatabaseService.initialize_database()


app.include_router(document_router)


@app.get("/")
def root():
    return {
        "message": "AI Document Intelligence Platform API is running."
    }
