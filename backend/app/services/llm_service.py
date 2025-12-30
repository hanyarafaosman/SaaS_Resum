import os
import json
from typing import Dict, Any, List
import requests

try:
    from langchain_google_genai import ChatGoogleGenerativeAI
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import JsonOutputParser
    from langchain_core.pydantic_v1 import BaseModel, Field
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

class LLMService:
    """
    Service for interacting with open-source LLM.
    Using Ollama (can run locally or on Cloud Run) or HuggingFace Inference API.
    For minimal cost, consider using smaller models like Mistral-7B or Llama-2-7B.
    """
    
    def __init__(self):
        self.ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
        self.hf_api_key = os.getenv("HUGGINGFACE_API_KEY", "")
        self.gemini_api_key = os.getenv("GEMINI_API_KEY", "")
        self.model = os.getenv("LLM_MODEL", "mistral")
        self.use_ollama = os.getenv("USE_OLLAMA", "true").lower() == "true"
        self.use_gemini = os.getenv("USE_GEMINI", "false").lower() == "true"
        
        # Initialize LangChain with Gemini
        if LANGCHAIN_AVAILABLE and self.use_gemini and self.gemini_api_key:
            self.llm = ChatGoogleGenerativeAI(
                model="gemini-2.5-flash",
                google_api_key=self.gemini_api_key,
                temperature=0.7,
                max_output_tokens=8192
            )
            self.json_parser = JsonOutputParser()
        elif GEMINI_AVAILABLE and self.use_gemini and self.gemini_api_key:
            # Fallback to direct Gemini API
            genai.configure(api_key=self.gemini_api_key)
            self.gemini_model = genai.GenerativeModel('gemini-2.5-flash')
            self.json_parser = None
    
    def optimize_resume_content(
        self, 
        resume_data: Dict[str, Any], 
        job_description: str
    ) -> Dict[str, Any]:
        """
        Use LLM to optimize resume content based on job description.
        """
        if LANGCHAIN_AVAILABLE and self.use_gemini and hasattr(self, 'llm'):
            return self._optimize_with_langchain(resume_data, job_description)
        
        # Fallback to original implementation
        prompt = self._build_optimization_prompt(resume_data, job_description)
        
        if self.use_gemini:
            response = self._call_gemini(prompt)
        elif self.use_ollama:
            response = self._call_ollama(prompt)
        else:
            response = self._call_huggingface(prompt)
        
        return self._parse_llm_response(response)
    
    def _optimize_with_langchain(
        self,
        resume_data: Dict[str, Any],
        job_description: str
    ) -> Dict[str, Any]:
        """Use LangChain for structured output - optimize each section separately."""
        try:
            print("=" * 80)
            print("LANGCHAIN - SECTIONAL OPTIMIZATION STARTING")
            print("=" * 80)
            
            # Step 1: Optimize Summary
            print("\n[1/3] Optimizing Professional Summary...")
            optimized_summary = self._optimize_summary(resume_data, job_description)
            
            # Step 2: Optimize Experience (one role at a time)
            print("\n[2/3] Optimizing Work Experience...")
            optimized_experience = self._optimize_experience(resume_data, job_description)
            
            # Step 3: Optimize Skills
            print("\n[3/3] Reorganizing Skills...")
            optimized_skills = self._optimize_skills(resume_data, job_description)
            
            result = {
                "optimized_summary": optimized_summary,
                "optimized_experience": optimized_experience,
                "optimized_skills": optimized_skills,
                "key_matches": self._extract_key_matches(job_description, resume_data),
                "suggestions": [
                    "Resume completely rebuilt for target role alignment",
                    "All sections optimized with role-specific keywords",
                    "Experience rewritten to highlight relevant achievements",
                    "Skills reorganized by job priority"
                ]
            }
            
            print("=" * 80)
            print("LANGCHAIN - SECTIONAL OPTIMIZATION COMPLETE")
            print("=" * 80)
            
            return result
        except Exception as e:
            print(f"Error in LangChain optimization: {e}")
            import traceback
            traceback.print_exc()
            return self._fallback_optimization()
    
    def _optimize_summary(self, resume_data: Dict[str, Any], job_description: str) -> str:
        """Optimize professional summary focused on target role."""
        try:
            prompt = f"""Analyze this job description and candidate summary. Write a powerful 3-4 sentence professional summary.

JOB DESCRIPTION:
{job_description[:1500]}

CURRENT SUMMARY:
{resume_data.get('summary', '')}

CANDIDATE BACKGROUND:
- {len(resume_data.get('experience', []))} work experiences
- Skills: {', '.join([s for cat in resume_data.get('skills', []) for s in cat.get('skills', [])][:10])}

REQUIREMENTS:
1. Start with target role title and years of experience
2. Highlight top 3 matching qualifications from job description
3. Include 5-7 critical keywords naturally (match job description terminology exactly)
4. Quantify major achievements with realistic metrics
5. Position as subject matter expert
6. Use credible, professional language (avoid hyperbole)
7. Ensure ATS compatibility with standard industry terms

CRITICAL: Maintain truthfulness - only reference real qualifications and achievements.

Respond with ONLY the optimized summary text (no JSON, no markdown, no quotes, just the paragraph):"""

            response = self.llm.invoke(prompt)
            summary = response.content.strip().strip('"\'`').replace('```', '').strip()
            print(f"✓ Summary optimized ({len(summary)} chars)")
            return summary
        except Exception as e:
            print(f"✗ Summary optimization failed: {e}")
            return resume_data.get('summary', '')
    
    def _optimize_experience(self, resume_data: Dict[str, Any], job_description: str) -> List[Dict[str, Any]]:
        """Optimize each work experience separately."""
        optimized_experiences = []
        experiences = resume_data.get('experience', [])
        used_terms = set()  # Track used terms to avoid duplication
        
        for idx, exp in enumerate(experiences):
            try:
                print(f"  Optimizing role {idx+1}/{len(experiences)}: {exp.get('title', 'Unknown')}...")
                
                # Build list of already used terms
                used_terms_str = ", ".join(list(used_terms)[:30]) if used_terms else "None yet"
                
                prompt = f"""Rewrite this work experience to align with the target role. CRITICAL: Maintain credibility and ATS compatibility.

TARGET ROLE REQUIREMENTS (Key Points):
{job_description[:2000]}

CURRENT EXPERIENCE:
Title: {exp.get('title', '')}
Company: {exp.get('company', '')}
Duration: {exp.get('start_date', '')} - {exp.get('end_date', 'Present')}
Current Description:
{chr(10).join(exp.get('description', []))}

CRITICAL RULES - ATS COMPATIBILITY & CREDIBILITY:

1. MAINTAIN TRUTHFULNESS:
   - Only reframe ACTUAL responsibilities and achievements
   - Use real metrics from original description, or add realistic estimates if missing
   - Never invent technologies, projects, or accomplishments not mentioned
   - Keep scope realistic (don't inflate team sizes, budgets, or impact)

2. ATS OPTIMIZATION:
   - Use exact keywords from job description (match terminology precisely)
   - Use standard industry terms (avoid creative or uncommon phrasing)
   - Keep bullet points concise (2 lines max per bullet)
   - Use clear section headers and standard formatting
   - Include technical terms in full form first, then acronyms (e.g., "Continuous Integration/Continuous Deployment (CI/CD)")

3. AVOID DUPLICATION:
   - Already used action verbs in previous roles: {used_terms_str}
   - Use DIFFERENT strong action verbs for each bullet (architected, spearheaded, engineered, optimized, drove, implemented, established, delivered, transformed, automated)
   - Never repeat the same verb twice in this role
   - Vary sentence structure and phrasing

4. BALANCED LANGUAGE:
   - Use strong but credible verbs (avoid hyperbole like "revolutionized", "groundbreaking", "best-in-class")
   - Quantify with realistic metrics (percentages, numbers, scale)
   - Focus on measurable outcomes, not vague claims
   - Be specific about technologies and methodologies used

5. RELEVANCE PRIORITIZATION:
   - Emphasize achievements that directly match job requirements
   - Place most relevant bullets first
   - Minimize or omit responsibilities unrelated to target role

Respond with JSON only (no markdown, no code blocks):
{{
  "title": "{exp.get('title', '')}",
  "company": "{exp.get('company', '')}",
  "location": "{exp.get('location', '')}",
  "start_date": "{exp.get('start_date', '')}",
  "end_date": {'"' + exp.get('end_date', '') + '"' if exp.get('end_date') else 'null'},
  "description": ["bullet 1 with specific metrics and unique action verb", "bullet 2 with different verb and clear outcome", "bullet 3 emphasizing job-relevant skill"],
  "achievements": []
}}"""

                response = self.llm.invoke(prompt)
                result = self.json_parser.parse(response.content)
                
                # Track used action verbs to avoid duplication
                for bullet in result.get('description', []):
                    first_word = bullet.split()[0].lower() if bullet.split() else ''
                    used_terms.add(first_word)
                
                optimized_experiences.append(result)
                print(f"  ✓ Role {idx+1} optimized with {len(result.get('description', []))} bullets")
                
            except Exception as e:
                print(f"  ✗ Role {idx+1} failed: {e}, keeping original")
                optimized_experiences.append(exp)
        
        return optimized_experiences
    
    def _optimize_skills(self, resume_data: Dict[str, Any], job_description: str) -> List[Dict[str, Any]]:
        """Reorganize skills based on job description priorities."""
        try:
            current_skills = resume_data.get('skills', [])
            skills_text = json.dumps(current_skills, indent=2)
            
            prompt = f"""Reorganize these skills to match job description priorities. Place most critical skills first.

JOB DESCRIPTION (Key Requirements):
{job_description[:2000]}

CURRENT SKILLS:
{skills_text}

INSTRUCTIONS:
1. Identify top priority skills from job description
2. Create categories that match job requirements (e.g., "Cloud Platforms", "DevOps & Automation")
3. Place most relevant skills first in each category
4. Ensure all job-required skills are featured prominently
5. Add proficiency context where relevant

Respond with JSON array only:
[
  {{
    "category": "Priority Category Name",
    "skills": ["most critical skill", "second skill", "..."]
  }}
]"""

            response = self.llm.invoke(prompt)
            result = self.json_parser.parse(response.content)
            print(f"✓ Skills reorganized into {len(result)} categories")
            return result
        except Exception as e:
            print(f"✗ Skills optimization failed: {e}")
            return resume_data.get('skills', [])
    
    def _extract_key_matches(self, job_description: str, resume_data: Dict[str, Any]) -> List[str]:
        """Extract key matching terms between job and resume."""
        # Simple keyword extraction - could be enhanced with NLP
        job_keywords = set(job_description.lower().split())
        resume_text = json.dumps(resume_data).lower()
        
        common_tech = ['aws', 'azure', 'gcp', 'kubernetes', 'docker', 'python', 'terraform', 
                       'ci/cd', 'microservices', 'devops', 'cloud', 'architect']
        
        matches = [kw for kw in common_tech if kw in job_keywords and kw in resume_text]
        return matches[:15]
    
    def _build_optimization_prompt(
        self, 
        resume_data: Dict[str, Any], 
        job_description: str
    ) -> str:
        """Build the prompt for LLM."""
        return f"""You are an elite executive resume writer and career strategist. Your task is to COMPLETELY REBUILD this resume from scratch to perfectly align with the target role.

TARGET JOB DESCRIPTION:
{job_description}

CANDIDATE'S RAW INFORMATION:
{json.dumps(resume_data, indent=2)}

YOUR MISSION - COMPLETE RESUME RECONSTRUCTION:

STEP 1 - DEEP ANALYSIS:
- Extract ALL key requirements, must-have skills, and preferred qualifications from the job description
- Identify the top 5-7 strongest matching points between candidate's background and job requirements
- Determine the narrative arc that positions this candidate as the PERFECT fit

STEP 2 - STRATEGIC SUMMARY CREATION:
- Write a powerful 3-4 sentence professional summary that:
  * Opens with the exact role title and years of relevant experience
  * Highlights the 3 strongest skill matches with quantifiable achievements
  * Incorporates 5-8 critical keywords from the job description naturally
  * Positions the candidate as a subject matter expert in the role's core domain

STEP 3 - EXPERIENCE TRANSFORMATION:
For EACH work experience:
- PRIORITIZE experiences most relevant to the target role (reorder if needed)
- REWRITE every bullet point from scratch to emphasize role-relevant achievements
- FOCUS on accomplishments that demonstrate job description requirements
- ADD metrics, percentages, scale indicators (team size, budget, users impacted)
- USE powerful action verbs: architected, spearheaded, drove, engineered, optimized, transformed, pioneered, accelerated
- ELIMINATE generic descriptions - every line must prove capability for THIS role
- QUANTIFY impact: cost savings, performance improvements, efficiency gains, revenue growth

STEP 4 - SKILLS ARCHITECTURE:
- REORGANIZE skills into categories that mirror job description priorities
- PLACE most critical skills first in each category
- ENSURE all required skills from job description are prominently featured
- ADD proficiency context where relevant (e.g., "Python (5+ years, production-scale applications)")

STEP 5 - KEYWORD INTEGRATION:
- NATURALLY weave job description keywords throughout (aim for 15-20 key terms)
- MATCH terminology exactly as used in job posting (e.g., "microservices" vs "micro-services")
- ENSURE ATS compatibility with industry-standard terms

CRITICAL RULES:
✓ REWRITE everything - don't just polish, REBUILD from ground up
✓ SPOTLIGHT the strongest 5-7 matching qualifications prominently
✓ QUANTIFY every achievement with numbers, percentages, or scale
✓ ELIMINATE weak verbs: worked, did, helped, assisted, responsible for, involved in
✓ TAILOR vocabulary to match the sophistication level of the job posting
✓ MAINTAIN truthfulness - emphasize and reframe real experience, never fabricate
✓ AIM for 100% alignment between resume content and job requirements

Respond with a JSON object containing:
{{
  "optimized_summary": "Compelling 3-4 sentence summary with achievements and keywords",
  "optimized_experience": [
    {{
      "title": "Job Title",
      "company": "Company Name",
      "location": "Location",
      "start_date": "MM/YYYY",
      "end_date": "MM/YYYY or null",
      "description": [
        "Achievement-focused bullet starting with strong action verb and including metrics",
        "Another quantifiable achievement demonstrating impact"
      ],
      "achievements": []
    }}
  ],
  "optimized_skills": [
    {{
      "category": "Category prioritized by job relevance",
      "skills": ["Most relevant skills first"]
    }}
  ],
  "key_matches": ["List of job keywords successfully integrated"],
  "suggestions": [
    "Specific improvements made (e.g., 'Replaced 3 instances of weak verbs')",
    "ATS compatibility notes",
    "Additional recommendations"
  ]
}}

JSON Response:"""
    
    def _call_ollama(self, prompt: str) -> str:
        """Call Ollama API."""
        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "top_p": 0.9,
                        "num_predict": 2000  # Limit response length
                    }
                },
                timeout=180  # Increased to 3 minutes
            )
            response.raise_for_status()
            return response.json().get("response", "")
        except Exception as e:
            print(f"Error calling Ollama: {e}")
            return ""
    
    def _call_huggingface(self, prompt: str) -> str:
        """Call HuggingFace Inference API."""
        try:
            headers = {"Authorization": f"Bearer {self.hf_api_key}"}
            
            # Try multiple models for better availability
            models = [
                "mistralai/Mistral-7B-Instruct-v0.3",
                "meta-llama/Meta-Llama-3-8B-Instruct",
                "microsoft/Phi-3-mini-4k-instruct"
            ]
            
            for model in models:
                try:
                    response = requests.post(
                        f"https://api-inference.huggingface.co/models/{model}",
                        headers=headers,
                        json={"inputs": prompt, "parameters": {"max_new_tokens": 2000, "return_full_text": False}},
                        timeout=60
                    )
                    
                    print(f"HuggingFace {model} status: {response.status_code}")
                    
                    if response.status_code == 200:
                        result = response.json()
                        if isinstance(result, list) and len(result) > 0:
                            return result[0].get("generated_text", "")
                        elif isinstance(result, dict):
                            return result.get("generated_text", result.get("text", ""))
                    else:
                        print(f"HuggingFace {model} error response: {response.text}")
                    
                except Exception as model_error:
                    print(f"Error with model {model}: {model_error}")
                    continue
            
            # If all models fail
            print("All HuggingFace models failed")
            return ""
            
        except Exception as e:
            print(f"Error calling HuggingFace: {e}")
            return ""
    
    def _parse_llm_response(self, response: str) -> Dict[str, Any]:
        """Parse LLM response to extract JSON."""
        if not response or not isinstance(response, str):
            print(f"Invalid response type: {type(response)}")
            return self._fallback_optimization()
        
        try:
            # Try to find JSON in the response
            start_idx = response.find("{")
            end_idx = response.rfind("}") + 1
            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                return json.loads(json_str)
        except Exception as e:
            print(f"Error parsing LLM response: {e}")
        
        return self._fallback_optimization()
    
    def _call_gemini(self, prompt: str) -> str:
        """Call Google Gemini API."""
        try:
            if not GEMINI_AVAILABLE:
                print("Gemini SDK not available")
                return ""
            
            print("=" * 80)
            print("SENDING REQUEST TO GEMINI API")
            print("=" * 80)
            print(f"Model: gemini-2.5-flash")
            print(f"Prompt length: {len(prompt)} characters")
            print("-" * 80)
            print("PROMPT:")
            print(prompt)
            print("=" * 80)
            
            response = self.gemini_model.generate_content(
                prompt,
                generation_config={
                    'temperature': 0.7,
                    'top_p': 0.9,
                    'max_output_tokens': 8192,
                },
                stream=False
            )
            
            response_text = "".join(part.text for part in response.parts) if response.parts else ""
            
            print("=" * 80)
            print("RECEIVED RESPONSE FROM GEMINI API")
            print("=" * 80)
            print(f"Response length: {len(response_text)} characters")
            print("-" * 80)
            print("RESPONSE:")
            print(response_text)
            print("=" * 80)
            
            return response_text
        except Exception as e:
            print(f"Error calling Gemini: {e}")
            return ""
    
    def _fallback_optimization(self) -> Dict[str, Any]:
        """Fallback response if LLM fails."""
        return {
            "optimized_summary": None,
            "optimized_experience": None,
            "optimized_skills": None,
            "key_matches": ["LLM service unavailable - using original content"],
            "suggestions": ["Consider setting up Gemini API (free tier available)"]
        }
