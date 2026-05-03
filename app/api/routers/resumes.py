import os
import shutil
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
from sqlalchemy.orm import Session
from app.db.database import get_db, SessionLocal
from app.db import models
from app import schemas
from app.api.deps import get_current_user
from typing import List
from app.services.parser import extract_text
from app.services.ai_service import extract_resume_metadata
from app.services import vector_service

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

def parse_and_update_metadata(resume_id: int, file_path: str, title: str = ""):
    db = SessionLocal()
    try:
        # Extract raw text
        text = extract_text(file_path)
        if text:
            # Extract metadata using AI
            metadata = extract_resume_metadata(text)
            
            # Update DB
            resume = db.query(models.Resume).filter(models.Resume.id == resume_id).first()
            if resume:
                resume.candidate_name = metadata.get("candidate_name")
                resume.candidate_email = metadata.get("candidate_email")
                resume.skills = metadata.get("skills")
                resume.experience = metadata.get("experience")
                db.commit()

            # Index resume in ChromaDB for vector search
            vector_service.index_resume(
                resume_id=resume_id,
                resume_text=text,
                metadata={
                    "title": title,
                    "candidate_name": metadata.get("candidate_name") or "",
                    "candidate_email": metadata.get("candidate_email") or "",
                    "skills": metadata.get("skills") or "",
                }
            )
    except Exception as e:
        print(f"Background metadata extraction failed: {e}")
    finally:
        db.close()

@router.post("/", response_model=schemas.ResumeResponse)
def upload_resume(
    background_tasks: BackgroundTasks,
    title: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if not file.filename.endswith((".pdf", ".doc", ".docx")):
        raise HTTPException(status_code=400, detail="Only PDF and DOC/DOCX files are allowed")
    
    file_path = os.path.join(UPLOAD_DIR, f"{current_user.id}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    new_resume = models.Resume(
        title=title,
        file_path=file_path,
        owner_id=current_user.id
    )
    db.add(new_resume)
    db.commit()
    db.refresh(new_resume)

    # Trigger background parsing + vector indexing
    background_tasks.add_task(parse_and_update_metadata, new_resume.id, file_path, title)

    return new_resume

@router.get("/", response_model=List[schemas.ResumeResponse])
def get_resumes(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    resumes = db.query(models.Resume).filter(models.Resume.owner_id == current_user.id).all()
    return resumes

@router.get("/{resume_id}", response_model=schemas.ResumeResponse)
def get_resume(resume_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    resume = db.query(models.Resume).filter(models.Resume.id == resume_id, models.Resume.owner_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    return resume

@router.delete("/{resume_id}")
def delete_resume(resume_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    resume = db.query(models.Resume).filter(models.Resume.id == resume_id, models.Resume.owner_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    # Delete file from disk
    if os.path.exists(resume.file_path):
        os.remove(resume.file_path)

    # Remove from vector index
    vector_service.delete_resume_from_index(resume_id)

    db.delete(resume)
    db.commit()
    return {"detail": "Resume deleted successfully"}
