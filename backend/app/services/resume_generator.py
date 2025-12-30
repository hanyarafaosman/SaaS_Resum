from typing import Dict, Any, List
from app.services.llm_service import LLMService

class ResumeGenerator:
    """
    Main service for generating optimized resumes.
    """
    
    def __init__(self):
        self.llm_service = LLMService()
    
    def generate_optimized_resume(
        self, 
        resume_data: Dict[str, Any], 
        job_description: str
    ) -> Dict[str, Any]:
        """
        Generate an optimized resume aligned with job description.
        """
        # Extract keywords first
        keywords = self.extract_keywords_from_job(job_description)
        
        # Get LLM optimization
        optimization = self.llm_service.optimize_resume_content(
            resume_data, 
            job_description
        )
        
        # If LLM optimization failed, provide basic keyword enhancement
        if not optimization.get("optimized_summary") and not optimization.get("optimized_experience"):
            optimization["key_matches"] = keywords
            optimization["suggestions"] = [
                "LLM optimization unavailable - using original content with keyword highlights",
                f"Detected {len(keywords)} relevant keywords from job description"
            ]
        
        # Merge optimized content with original data
        optimized_resume = self._merge_optimization(resume_data, optimization)
        
        return optimized_resume
    
    def _merge_optimization(
        self, 
        original_data: Dict[str, Any], 
        optimization: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Merge LLM optimization with original resume data.
        """
        result = original_data.copy()
        
        # Update summary if optimized
        if optimization.get("optimized_summary"):
            result["summary"] = optimization["optimized_summary"]
        
        # Update experience if optimized
        if optimization.get("optimized_experience"):
            result["experience"] = optimization["optimized_experience"]
        
        # Update skills if optimized
        if optimization.get("optimized_skills"):
            result["skills"] = optimization["optimized_skills"]
        
        # Add metadata
        result["optimization_metadata"] = {
            "key_matches": optimization.get("key_matches", []),
            "suggestions": optimization.get("suggestions", [])
        }
        
        return result
    
    def extract_keywords_from_job(self, job_description: str) -> List[str]:
        """
        Extract key skills and requirements from job description.
        """
        # Simple keyword extraction (can be enhanced with NLP)
        common_skills = [
            "python", "java", "javascript", "react", "angular", "vue",
            "docker", "kubernetes", "aws", "gcp", "azure",
            "sql", "nosql", "mongodb", "postgresql",
            "git", "ci/cd", "agile", "scrum"
        ]
        
        job_lower = job_description.lower()
        found_keywords = [skill for skill in common_skills if skill in job_lower]
        
        return found_keywords
