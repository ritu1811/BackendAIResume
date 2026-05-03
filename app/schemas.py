from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# ─────────────────────────────────────────────
# User Schemas
# ─────────────────────────────────────────────
class UserBase(BaseModel):
    email: EmailStr
    username: str


class UserCreate(UserBase):
    password: str


class UserResponse(UserBase):
    id: int

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: Optional[str] = None


# ─────────────────────────────────────────────
# Resume Schemas
# ─────────────────────────────────────────────
class ResumeBase(BaseModel):
    title: str


class ResumeCreate(ResumeBase):
    pass


class ResumeResponse(ResumeBase):
    id: int
    candidate_name: Optional[str] = None
    candidate_email: Optional[str] = None
    skills: Optional[str] = None
    experience: Optional[str] = None
    file_path: str
    owner_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ─────────────────────────────────────────────
# Job Description Schemas
# ─────────────────────────────────────────────
class JobBase(BaseModel):
    title: str
    description: str
    requirements: str


class JobCreate(JobBase):
    pass


class JobResponse(JobBase):
    id: int
    owner_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ─────────────────────────────────────────────
# AI Schemas
# ─────────────────────────────────────────────
class AIRankingRequest(BaseModel):
    resume_id: int
    job_id: int


class AIRankingResponse(BaseModel):
    match_score: int
    missing_skills: List[str]
    candidate_strengths: List[str]
    short_summary: str


class AIQuestionRequest(BaseModel):
    resume_id: int
    job_id: int


class AIQuestionResponse(BaseModel):
    technical_questions: List[str]
    project_related_questions: List[str]
    behavioral_questions: List[str]


# ─────────────────────────────────────────────
# Vector Search Schemas
# ─────────────────────────────────────────────
class ResumeSearchRequest(BaseModel):
    query: str
    top_k: int = 5


class ResumeSearchResult(BaseModel):
    resume_id: int
    similarity_score: float
    metadata: dict
    snippet: str


class ResumeSearchResponse(BaseModel):
    results: List[ResumeSearchResult]
    total: int
