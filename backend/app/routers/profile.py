"""
User profile management endpoints.
Allows users to save and load their resume data for reuse.
"""

from fastapi import APIRouter, HTTPException
from app.models import SaveProfileRequest, LoadProfileRequest, ResumeData
from app.services.database_service import DatabaseService

router = APIRouter(prefix="/api/v1/profile", tags=["User Profile"])
database_service = DatabaseService()

@router.post("/save")
async def save_profile(request: SaveProfileRequest):
    """
    Save user profile for future use.
    User can provide email or any unique identifier.
    """
    try:
        # Convert ResumeData to dict for storage
        profile_dict = request.profile_data.dict()
        
        success = database_service.save_user_profile(
            user_id=request.user_id,
            profile_data=profile_dict
        )
        
        if success:
            return {
                "success": True,
                "message": "Profile saved successfully",
                "user_id": request.user_id
            }
        else:
            raise HTTPException(
                status_code=500,
                detail="Failed to save profile. Firestore may not be configured."
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving profile: {str(e)}")

@router.get("/load/{email}")
async def load_profile_by_email(email: str):
    """
    Load user profile by email (GET request).
    Simple way to retrieve saved profile using email.
    Example: GET /api/v1/profile/load/john@example.com
    """
    try:
        profile_data = database_service.load_user_profile(user_id=email)
        
        if profile_data:
            return {
                "success": True,
                "profile_data": profile_data,
                "email": email
            }
        else:
            return {
                "success": False,
                "message": "No profile found for this email",
                "email": email
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading profile: {str(e)}")

@router.post("/load")
async def load_profile(request: LoadProfileRequest):
    """
    Load user profile by user_id (POST request).
    Returns the saved resume data if found.
    """
    try:
        profile_data = database_service.load_user_profile(user_id=request.user_id)
        
        if profile_data:
            return {
                "success": True,
                "profile_data": profile_data,
                "user_id": request.user_id
            }
        else:
            return {
                "success": False,
                "message": "No profile found for this user",
                "user_id": request.user_id
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading profile: {str(e)}")

@router.delete("/delete")
async def delete_profile(request: LoadProfileRequest):
    """
    Delete user profile.
    """
    try:
        success = database_service.delete_user_profile(user_id=request.user_id)
        
        if success:
            return {
                "success": True,
                "message": "Profile deleted successfully",
                "user_id": request.user_id
            }
        else:
            raise HTTPException(
                status_code=500,
                detail="Failed to delete profile"
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting profile: {str(e)}")

@router.get("/check/{user_id}")
async def check_profile_exists(user_id: str):
    """
    Check if a profile exists for the given user_id.
    """
    try:
        profile_data = database_service.load_user_profile(user_id=user_id)
        
        return {
            "exists": profile_data is not None,
            "user_id": user_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error checking profile: {str(e)}")
