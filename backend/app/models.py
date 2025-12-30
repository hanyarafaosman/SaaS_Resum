from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
from datetime import date

class Education(BaseModel):
    degree: str
    institution: str
    location: str
    start_date: str
    end_date: Optional[str] = None
    gpa: Optional[str] = None
    description: Optional[str] = None

class Experience(BaseModel):
    title: str
    company: str
    location: str
    start_date: str
    end_date: Optional[str] = None
    description: List[str]
    achievements: Optional[List[str]] = []

class Skill(BaseModel):
    category: str
    skills: List[str]

class ContactInfo(BaseModel):
    full_name: str
    email: EmailStr
    phone: str
    location: str
    linkedin: Optional[str] = None
    github: Optional[str] = None
    portfolio: Optional[str] = None

class ResumeData(BaseModel):
    contact: ContactInfo
    summary: Optional[str] = None
    education: List[Education]
    experience: List[Experience]
    skills: List[Skill]
    certifications: Optional[List[str]] = []
    languages: Optional[List[str]] = []

class ResumeRequest(BaseModel):
    resume_data: ResumeData
    job_description: str
    format: str = Field(default="pdf", pattern="^(pdf|docx|both)$")

class UserProfile(BaseModel):
    """User profile for storing resume data."""
    user_id: str  # Email or unique identifier
    contact: ContactInfo
    summary: Optional[str] = None
    education: List[Education] = []
    experience: List[Experience] = []
    skills: List[Skill] = []
    certifications: Optional[List[str]] = []
    languages: Optional[List[str]] = []
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

class SaveProfileRequest(BaseModel):
    """Request to save user profile."""
    user_id: str
    profile_data: ResumeData

class LoadProfileRequest(BaseModel):
    """Request to load user profile."""
    user_id: str

class ResumeResponse(BaseModel):
    success: bool
    message: str
    resume_id: Optional[str] = None
    pdf_url: Optional[str] = None
    docx_url: Optional[str] = None
    optimized_content: Optional[dict] = None
