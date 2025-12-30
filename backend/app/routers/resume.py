from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
import os

from app.models import ResumeRequest, ResumeResponse
from app.services.resume_generator import ResumeGenerator
from app.services.document_service import DocumentService
from app.services.database_service import DatabaseService

router = APIRouter()
resume_generator = ResumeGenerator()
document_service = DocumentService()
database_service = DatabaseService()

@router.post("/generate-resume", response_model=ResumeResponse)
async def generate_resume(request: ResumeRequest, background_tasks: BackgroundTasks):
    """
    Generate an optimized resume based on user data and job description.
    """
    try:
        # Convert request to dict
        resume_data = request.resume_data.dict()
        
        # Generate optimized resume content
        optimized_resume = resume_generator.generate_optimized_resume(
            resume_data, 
            request.job_description
        )
        
        # Generate documents based on requested format
        pdf_path = None
        docx_path = None
        
        if request.format in ["pdf", "both"]:
            pdf_path = document_service.generate_pdf(optimized_resume)
        
        if request.format in ["docx", "both"]:
            docx_path = document_service.generate_docx(optimized_resume)
        
        # Extract resume ID from file path
        resume_id = os.path.splitext(os.path.basename(pdf_path or docx_path))[0].replace('resume_', '')
        
        # Save to Firestore for analytics (async, non-blocking)
        background_tasks.add_task(
            database_service.save_resume_generation,
            resume_id,
            resume_data,
            request.job_description,
            optimized_resume.get("optimization_metadata", {})
        )
        
        # In production, upload to GCS and return public URLs
        # For now, return file paths
        return ResumeResponse(
            success=True,
            message="Resume generated successfully",
            resume_id=resume_id,
            pdf_url=f"/api/v1/download/{os.path.basename(pdf_path)}" if pdf_path else None,
            docx_url=f"/api/v1/download/{os.path.basename(docx_path)}" if docx_path else None,
            optimized_content=optimized_resume.get("optimization_metadata")
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating resume: {str(e)}")

@router.get("/download/{filename}")
async def download_file(filename: str):
    """
    Download generated resume file.
    """
    file_path = document_service.output_dir / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    media_type = "application/pdf" if filename.endswith(".pdf") else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    
    return FileResponse(
        path=str(file_path),
        media_type=media_type,
        filename=filename
    )

@router.get("/keywords")
async def extract_keywords(job_description: str):
    """
    Extract keywords from job description.
    """
    keywords = resume_generator.extract_keywords_from_job(job_description)
    return {"keywords": keywords}
