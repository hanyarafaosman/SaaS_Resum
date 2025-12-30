from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from app.services.database_service import DatabaseService

router = APIRouter()
database_service = DatabaseService()

@router.get("/analytics/summary")
async def get_analytics_summary():
    """
    Get aggregate analytics summary across all resume generations.
    
    Returns:
    - Total resumes generated
    - Job categories breakdown
    - Experience levels distribution
    - Average skills count
    - Top keywords
    """
    try:
        summary = database_service.get_analytics_summary()
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching analytics: {str(e)}")

@router.get("/analytics/skills-trends")
async def get_skills_trends(days: int = Query(default=30, ge=1, le=365)):
    """
    Get trending skills from recent resume generations.
    
    Parameters:
    - days: Number of days to analyze (default: 30)
    
    Returns:
    - Trending skills with frequency counts
    - Analysis period
    """
    try:
        trends = database_service.get_skills_trends(days=days)
        return trends
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching skills trends: {str(e)}")

@router.get("/analytics/health")
async def get_analytics_health():
    """
    Check if analytics/database service is operational.
    """
    if database_service.db is None:
        return {
            "status": "disabled",
            "message": "Firestore is not configured. Set USE_FIRESTORE=true to enable analytics.",
            "firestore_enabled": False
        }
    
    try:
        # Try to access Firestore
        database_service.db.collection('resume_generations').limit(1).get()
        return {
            "status": "operational",
            "message": "Analytics service is running",
            "firestore_enabled": True,
            "project_id": database_service.project_id
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Firestore connection error: {str(e)}",
            "firestore_enabled": True
        }
