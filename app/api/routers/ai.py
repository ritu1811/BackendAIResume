from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db import models
from app import schemas
from app.api.deps import get_current_user
from app.services.parser import extract_text
from app.services.ai_service import rank_resume, generate_questions
from app.services import vector_service

router = APIRouter()

@router.post("/rank", response_model=schemas.AIRankingResponse)
def rank_candidate(request: schemas.AIRankingRequest, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    resume = db.query(models.Resume).filter(models.Resume.id == request.resume_id, models.Resume.owner_id == current_user.id).first()
    job = db.query(models.JobDescription).filter(models.JobDescription.id == request.job_id, models.JobDescription.owner_id == current_user.id).first()
    
    if not resume or not job:
        raise HTTPException(status_code=404, detail="Resume or Job Description not found")
        
    resume_text = extract_text(resume.file_path)
    if not resume_text:
        raise HTTPException(status_code=400, detail="Could not extract text from resume file")
        
    job_text = f"{job.title}\n{job.description}\n{job.requirements}"
    
    result = rank_resume(resume_text, job_text)
    
    # Optionally save the result in resume metadata here
    if resume.skills is None and "candidate_strengths" in result:
        resume.skills = ", ".join(result["candidate_strengths"])
        db.commit()
        
    return result

@router.post("/questions", response_model=schemas.AIQuestionResponse)
def generate_interview_questions(request: schemas.AIQuestionRequest, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    resume = db.query(models.Resume).filter(models.Resume.id == request.resume_id, models.Resume.owner_id == current_user.id).first()
    job = db.query(models.JobDescription).filter(models.JobDescription.id == request.job_id, models.JobDescription.owner_id == current_user.id).first()
    
    if not resume or not job:
        raise HTTPException(status_code=404, detail="Resume or Job Description not found")
        
    resume_text = extract_text(resume.file_path)
    job_text = f"{job.title}\n{job.description}\n{job.requirements}"
    
    result = generate_questions(resume_text, job_text)
    return result


@router.post("/search", response_model=schemas.ResumeSearchResponse)
def search_resumes_by_query(
    request: schemas.ResumeSearchRequest,
    current_user: models.User = Depends(get_current_user)
):
    """
    Semantic resume search using vector embeddings.
    Provide a natural language query (e.g. a job description or skill set)
    and get back the most relevant resumes ranked by semantic similarity.
    """
    raw_results = vector_service.search_resumes(
        query=request.query,
        top_k=request.top_k
    )
    return {
        "results": raw_results,
        "total": len(raw_results)
    }
