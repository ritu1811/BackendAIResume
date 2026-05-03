from fastapi import FastAPI
from app.db.database import engine, Base
from app.api.routers import auth, resumes, jobs, ai

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Recruitment Platform",
    description="""
**Transforming Hiring with Artificial Intelligence**

Welcome to the next generation of recruitment. This backend leverages AI to make hiring smarter, faster, and more accurate.

### 🚀 Core Features

* **Intelligent Candidate Ranking**
  Instantly evaluate and score applicant resumes against specific job requirements.

* **Smart Interview Generation**
  Dynamically formulate targeted technical and behavioral questions tailored to each candidate.

* **Effortless Document Management**
  Securely upload, parse, and organize candidate resumes and job descriptions.
    """,
    version="1.0.0"
)

app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(resumes.router, prefix="/api/resumes", tags=["Resume Management"])
app.include_router(jobs.router, prefix="/api/jobs", tags=["Job Description Management"])
app.include_router(ai.router, prefix="/api/ai", tags=["AI Integration"])

from scalar_fastapi import get_scalar_api_reference

@app.get("/scalar", include_in_schema=False)
async def scalar_html():
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title=app.title,
    )

@app.get("/")
def root():
    return {"message": "Welcome to AI Recruitment Backend API"}
