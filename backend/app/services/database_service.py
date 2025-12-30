import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from google.cloud import firestore
from google.api_core import exceptions
import hashlib
import json

class DatabaseService:
    """
    Service for Firestore database operations.
    Stores resume generation data and provides analytics.
    """
    
    def __init__(self):
        self.project_id = os.getenv("GCP_PROJECT_ID", "resume-saas-gen")
        self.use_firestore = os.getenv("USE_FIRESTORE", "false").lower() == "true"
        
        if self.use_firestore:
            try:
                self.db = firestore.Client(project=self.project_id)
                print(f"✓ Firestore connected: {self.project_id}")
            except Exception as e:
                print(f"✗ Firestore connection failed: {e}")
                self.db = None
        else:
            self.db = None
            print("ℹ Firestore disabled (USE_FIRESTORE=false)")
    
    def save_resume_generation(
        self,
        resume_id: str,
        resume_data: Dict[str, Any],
        job_description: str,
        optimized_content: Dict[str, Any]
    ) -> bool:
        """Save resume generation data for analytics."""
        if not self.db:
            return False
        
        try:
            # Anonymize sensitive data
            anonymized_data = self._anonymize_resume(resume_data)
            
            # Extract analytics metadata
            metadata = self._extract_metadata(resume_data, job_description, optimized_content)
            
            doc_ref = self.db.collection('resume_generations').document(resume_id)
            doc_ref.set({
                'resume_id': resume_id,
                'timestamp': firestore.SERVER_TIMESTAMP,
                'anonymized_resume': anonymized_data,
                'job_category': metadata['job_category'],
                'experience_level': metadata['experience_level'],
                'skills_count': metadata['skills_count'],
                'job_description_length': len(job_description),
                'keywords_matched': optimized_content.get('key_matches', []),
                'optimization_applied': True,
                'experience_years': metadata['experience_years']
            })
            
            print(f"✓ Saved resume generation: {resume_id}")
            return True
        except Exception as e:
            print(f"✗ Failed to save resume: {e}")
            return False
    
    def _anonymize_resume(self, resume_data: Dict[str, Any]) -> Dict[str, Any]:
        """Remove PII (Personally Identifiable Information)."""
        anonymized = resume_data.copy()
        
        # Hash contact information
        if 'contact' in anonymized:
            contact = anonymized['contact']
            anonymized['contact'] = {
                'full_name': self._hash_string(contact.get('full_name', '')),
                'email': self._hash_string(contact.get('email', '')),
                'phone': self._hash_string(contact.get('phone', '')),
                'location': contact.get('location', ''),  # Keep location (general)
                'linkedin': 'anonymized',
                'github': 'anonymized',
                'portfolio': 'anonymized'
            }
        
        # Anonymize company names but keep roles
        if 'experience' in anonymized:
            for exp in anonymized['experience']:
                exp['company'] = self._hash_string(exp.get('company', ''))
        
        # Keep education institution types but anonymize names
        if 'education' in anonymized:
            for edu in anonymized['education']:
                edu['institution'] = self._hash_string(edu.get('institution', ''))
        
        return anonymized
    
    def _hash_string(self, text: str) -> str:
        """Create anonymous hash of string."""
        return hashlib.sha256(text.encode()).hexdigest()[:16]
    
    def _extract_metadata(
        self,
        resume_data: Dict[str, Any],
        job_description: str,
        optimized_content: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Extract analytics metadata."""
        
        # Calculate total experience years
        experience_years = 0
        for exp in resume_data.get('experience', []):
            start = exp.get('start_date', '')
            end = exp.get('end_date', 'Present')
            # Simple year calculation (can be enhanced)
            if start:
                try:
                    start_year = int(start.split('/')[-1]) if '/' in start else int(start[:4])
                    end_year = datetime.now().year if end == 'Present' else int(end.split('/')[-1]) if '/' in end else int(end[:4])
                    experience_years += (end_year - start_year)
                except:
                    pass
        
        # Determine experience level
        if experience_years < 2:
            level = 'Junior'
        elif experience_years < 5:
            level = 'Mid-Level'
        elif experience_years < 10:
            level = 'Senior'
        else:
            level = 'Executive'
        
        # Categorize job (simplified)
        job_lower = job_description.lower()
        if 'cloud' in job_lower or 'architect' in job_lower:
            category = 'Cloud Architecture'
        elif 'devops' in job_lower or 'sre' in job_lower:
            category = 'DevOps/SRE'
        elif 'data' in job_lower or 'scientist' in job_lower:
            category = 'Data Science'
        elif 'frontend' in job_lower or 'react' in job_lower:
            category = 'Frontend Development'
        elif 'backend' in job_lower or 'api' in job_lower:
            category = 'Backend Development'
        else:
            category = 'Software Engineering'
        
        # Count unique skills
        all_skills = []
        for skill_cat in resume_data.get('skills', []):
            all_skills.extend(skill_cat.get('skills', []))
        
        return {
            'experience_years': experience_years,
            'experience_level': level,
            'job_category': category,
            'skills_count': len(all_skills)
        }
    
    def get_analytics_summary(self) -> Dict[str, Any]:
        """Get aggregate analytics across all resume generations."""
        if not self.db:
            return {'error': 'Firestore not configured'}
        
        try:
            resumes_ref = self.db.collection('resume_generations')
            docs = resumes_ref.stream()
            
            total_resumes = 0
            job_categories = {}
            experience_levels = {}
            avg_skills = 0
            all_keywords = []
            
            for doc in docs:
                data = doc.to_dict()
                total_resumes += 1
                
                # Aggregate by category
                category = data.get('job_category', 'Unknown')
                job_categories[category] = job_categories.get(category, 0) + 1
                
                # Aggregate by experience level
                level = data.get('experience_level', 'Unknown')
                experience_levels[level] = experience_levels.get(level, 0) + 1
                
                # Average skills
                avg_skills += data.get('skills_count', 0)
                
                # Collect keywords
                all_keywords.extend(data.get('keywords_matched', []))
            
            # Calculate averages
            if total_resumes > 0:
                avg_skills = avg_skills / total_resumes
            
            # Top keywords
            from collections import Counter
            top_keywords = Counter(all_keywords).most_common(20)
            
            return {
                'total_resumes_generated': total_resumes,
                'job_categories': job_categories,
                'experience_levels': experience_levels,
                'average_skills_count': round(avg_skills, 1),
                'top_keywords': [{'keyword': k, 'count': c} for k, c in top_keywords],
                'last_updated': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error getting analytics: {e}")
            return {'error': str(e)}
    
    def get_skills_trends(self, days: int = 30) -> Dict[str, Any]:
        """Get trending skills from recent resume generations."""
        if not self.db:
            return {'error': 'Firestore not configured'}
        
        try:
            from datetime import timedelta
            cutoff_date = datetime.now() - timedelta(days=days)
            
            resumes_ref = self.db.collection('resume_generations').where(
                'timestamp', '>=', cutoff_date
            )
            docs = resumes_ref.stream()
            
            all_keywords = []
            for doc in docs:
                data = doc.to_dict()
                all_keywords.extend(data.get('keywords_matched', []))
            
            from collections import Counter
            trending_skills = Counter(all_keywords).most_common(30)
            
            return {
                'period_days': days,
                'trending_skills': [
                    {'skill': skill, 'frequency': count, 'trend': 'up'} 
                    for skill, count in trending_skills
                ],
                'analysis_date': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error getting skills trends: {e}")
            return {'error': str(e)}
    
    # ==================== USER PROFILE METHODS ====================
    
    def save_user_profile(self, user_id: str, profile_data: Dict[str, Any]) -> bool:
        """Save user profile for reuse across multiple resume generations."""
        if not self.db:
            print("⚠ Firestore not available, cannot save profile")
            return False
        
        try:
            # Hash user_id for privacy
            hashed_user_id = hashlib.sha256(user_id.encode()).hexdigest()
            
            doc_ref = self.db.collection('user_profiles').document(hashed_user_id)
            doc_ref.set({
                'user_id_hash': hashed_user_id,
                'profile_data': profile_data,
                'created_at': firestore.SERVER_TIMESTAMP,
                'updated_at': firestore.SERVER_TIMESTAMP,
                'version': 1
            }, merge=True)
            
            print(f"✓ Saved user profile: {user_id}")
            return True
        except Exception as e:
            print(f"✗ Failed to save user profile: {e}")
            return False
    
    def load_user_profile(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Load user profile by user_id."""
        if not self.db:
            print("⚠ Firestore not available, cannot load profile")
            return None
        
        try:
            # Hash user_id to match saved hash
            hashed_user_id = hashlib.sha256(user_id.encode()).hexdigest()
            
            doc_ref = self.db.collection('user_profiles').document(hashed_user_id)
            doc = doc_ref.get()
            
            if doc.exists:
                data = doc.to_dict()
                print(f"✓ Loaded user profile: {user_id}")
                return data.get('profile_data')
            else:
                print(f"ℹ No profile found for user: {user_id}")
                return None
        except Exception as e:
            print(f"✗ Failed to load user profile: {e}")
            return None
    
    def delete_user_profile(self, user_id: str) -> bool:
        """Delete user profile."""
        if not self.db:
            return False
        
        try:
            hashed_user_id = hashlib.sha256(user_id.encode()).hexdigest()
            self.db.collection('user_profiles').document(hashed_user_id).delete()
            print(f"✓ Deleted user profile: {user_id}")
            return True
        except Exception as e:
            print(f"✗ Failed to delete user profile: {e}")
            return False

