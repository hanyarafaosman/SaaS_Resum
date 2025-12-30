from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import uvicorn
import os

from app.models import ResumeRequest, ResumeResponse
from app.routers import resume, analytics, profile

app = FastAPI(
    title="Resume Generator API",
    description="AI-powered resume generation aligned with job descriptions",
    version="1.0.0"
)

# CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(resume.router, prefix="/api/v1", tags=["resume"])
app.include_router(analytics.router, prefix="/api/v1", tags=["analytics"])
app.include_router(profile.router, tags=["profile"])

@app.get("/")
async def root():
    return {
        "message": "Resume Generator API",
        "status": "running",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)
