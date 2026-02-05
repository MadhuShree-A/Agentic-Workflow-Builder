from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from .db.database import init_db
from .routers import workflows, runs
from .core.config import settings

# Initialize FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Build and run multi-step AI workflows with automatic context passing",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(workflows.router)
app.include_router(runs.router)

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    init_db()
    print(f"{'='*50}")
    print(f"  {settings.PROJECT_NAME}")
    print(f"  API running at http://localhost:8000")
    print(f"  Docs at http://localhost:8000/docs")
    print(f"{'='*50}")

# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "project": settings.PROJECT_NAME,
        "models_available": settings.AVAILABLE_MODELS
    }

# API info endpoint
@app.get("/api/info")
def api_info():
    return {
        "name": settings.PROJECT_NAME,
        "version": "1.0.0",
        "models": settings.AVAILABLE_MODELS,
        "criteria_types": [
            {"value": "contains", "label": "Contains Text"},
            {"value": "regex", "label": "Regex Match"},
            {"value": "json", "label": "Valid JSON"},
            {"value": "llm_judge", "label": "LLM Judge"}
        ]
    }

# Serve frontend (if exists)
frontend_path = os.path.join(os.path.dirname(__file__), "../../frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")
    
    @app.get("/")
    def serve_frontend():
        return FileResponse(os.path.join(frontend_path, "index.html"))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
