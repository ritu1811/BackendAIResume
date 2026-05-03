import json
import os
from google import genai
from pydantic import BaseModel
from typing import List, Optional

from app.core.config import settings

# Initialize client using the new official SDK
client = None
if settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "your-gemini-api-key":
    client = genai.Client(api_key=settings.GEMINI_API_KEY)

# Define schemas for structured outputs
class AIRankingResult(BaseModel):
    match_score: int
    missing_skills: List[str]
    candidate_strengths: List[str]
    short_summary: str

class AIQuestionResult(BaseModel):
    technical_questions: List[str]
    project_related_questions: List[str]
    behavioral_questions: List[str]

class ResumeMetadataResult(BaseModel):
    candidate_name: Optional[str]
    candidate_email: Optional[str]
    skills: Optional[str]
    experience: Optional[str]

def extract_resume_metadata(resume_text: str) -> dict:
    if not client:
        return {
            "candidate_name": "Unknown",
            "candidate_email": "unknown@example.com",
            "skills": "Python, API",
            "experience": "2 years of experience"
        }
    
    prompt = f"""
    Extract the following metadata from the resume text below:
    - Name of the candidate
    - Email address of the candidate
    - Skills (comma separated string)
    - Experience summary (short paragraph)

    Resume Text:
    {resume_text}
    """
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config={
                'response_mime_type': 'application/json',
                'response_schema': ResumeMetadataResult,
            },
        )
        return json.loads(response.text)
    except Exception as e:
        print(f"Error extracting metadata: {e}")
        return {
            "candidate_name": None,
            "candidate_email": None,
            "skills": None,
            "experience": None
        }

def rank_resume(resume_text: str, job_description: str) -> dict:
    if not client:
        return {
            "match_score": 85,
            "missing_skills": ["Docker", "Kubernetes"],
            "candidate_strengths": ["Python", "FastAPI", "SQL"],
            "short_summary": "Strong candidate for backend development with good Python skills."
        }
    
    prompt = f"""
    Analyze the following resume against the job description.
    Provide a match score (0-100), list of missing skills, list of candidate strengths, and a short summary.
    
    Job Description:
    {job_description}

    Resume:
    {resume_text}
    """
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config={
                'response_mime_type': 'application/json',
                'response_schema': AIRankingResult,
            },
        )
        return json.loads(response.text)
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        return {
            "match_score": 0,
            "missing_skills": ["Error analyzing skills"],
            "candidate_strengths": ["Error analyzing strengths"],
            "short_summary": "Failed to analyze resume with AI."
        }

def generate_questions(resume_text: str, job_description: str) -> dict:
    if not client:
        return {
            "technical_questions": ["Explain how you use FastAPI?", "How do you optimize SQL queries?"],
            "project_related_questions": ["Can you describe your role in your last project?"],
            "behavioral_questions": ["Tell me about a time you faced a tight deadline."]
        }
        
    prompt = f"""
    Based on the following resume and job description, generate interview questions.
    Provide lists of technical questions, project-related questions, and behavioral questions.

    Job Description:
    {job_description}

    Resume:
    {resume_text}
    """
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config={
                'response_mime_type': 'application/json',
                'response_schema': AIQuestionResult,
            },
        )
        return json.loads(response.text)
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        return {
            "technical_questions": ["Error generating questions"],
            "project_related_questions": ["Error generating questions"],
            "behavioral_questions": ["Error generating questions"]
        }
