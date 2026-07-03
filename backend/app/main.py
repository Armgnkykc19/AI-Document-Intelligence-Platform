from fastapi import FastAPI
from app.routes.document_routes import router as document_router

app = FastAPI(
    title="AI Document Intelligence Platform",
    description="Backend API for document analysis using AI.",
    version="0.1.0"
)

app.include_router(document_router)


@app.get("/")
def root():
    return {
        "message": "AI Document Intelligence Platform API is running"
    }
