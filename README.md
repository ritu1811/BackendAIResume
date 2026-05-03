# AI Recruitment Platform 🚀

A production-ready backend system built with **FastAPI** and **PostgreSQL** that empowers recruiters to upload resumes, manage job descriptions, and leverage **Google Gemini AI** to rank candidates and generate tailored interview questions. Features **semantic resume search** powered by vector embeddings and ChromaDB.

---

## ✨ Features

- **JWT Authentication**: Secure recruiter signup and login. Login with either username or email.
- **Resume Management**: Upload PDF/DOCX resumes, view, and delete them.
- **AI Metadata Extraction**: Automatically extracts candidate name, email, and skills from resumes in the background.
- **Job Description Management**: Create, view, and delete job descriptions.
- **AI Resume Ranking**: Matches resumes against job descriptions and returns a match score, missing skills, candidate strengths, and a summary.
- **AI Interview Question Generation**: Generates technical, project-related, and behavioral interview questions tailored to each candidate.
- **Vector Semantic Search (New!)**: Search resumes using natural language queries powered by Gemini embeddings and ChromaDB.

---

## 🛠 Technology Stack

| Layer | Technology |
|---|---|
| Backend Framework | FastAPI |
| Database | PostgreSQL (via SQLAlchemy ORM) |
| Migrations | Alembic |
| AI Integration | Google Gemini AI (`gemini-2.5-flash`, `text-embedding-004`) |
| Vector Database | ChromaDB (local persistent) |
| Document Parsing | PyPDF2, python-docx |
| Authentication | JWT via python-jose, bcrypt via passlib |
| Containerization | Docker & Docker Compose |

---

## ⚙️ Setup Instructions

### 1. Clone the Repository
```bash
git clone <your-repository-url>
cd <repository-folder>
```

### 2. Configure Environment Variables
Copy the example environment file and fill in your real values:
```bash
cp .env.example .env
```

Open the `.env` file and set:
- `SECRET_KEY`: Generate one with `python -c "import secrets; print(secrets.token_hex(32))"`
- `GEMINI_API_KEY`: Get from [Google AI Studio](https://aistudio.google.com/app/apikey)

> ⚠️ **Never commit your `.env` file to GitHub!** It is already in `.gitignore`.

### 3. Run with Docker (Recommended)
Make sure Docker Desktop is running, then:
```bash
docker-compose up -d --build
```
The API will be available at: `http://localhost:8000`

### 4. Manual Local Setup (Without Docker)

**Prerequisites:** PostgreSQL must be installed and running locally.

```bash
# Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Update DATABASE_URL in .env to use localhost instead of db
# DATABASE_URL=postgresql://postgres:postgres@localhost:5432/recruitment_db

# Start the server
python -m uvicorn app.main:app --reload
```

---

## 📖 API Documentation

Once the server is running, visit the interactive documentation at:
- **Scalar UI (Premium)**: `http://localhost:8000/scalar`
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

---

## 🗺️ Example Workflow

| Step | Method | Endpoint | Description |
|---|---|---|---|
| 1 | `POST` | `/api/auth/signup` | Create a recruiter account |
| 2 | `POST` | `/api/auth/login` | Login and get a JWT token |
| 3 | `POST` | `/api/resumes/` | Upload a candidate's resume (PDF/DOCX) |
| 4 | `POST` | `/api/jobs/` | Create a job description |
| 5 | `POST` | `/api/ai/rank` | AI ranks the resume against the job |
| 6 | `POST` | `/api/ai/questions` | AI generates interview questions |
| 7 | `POST` | `/api/ai/search` | Search resumes using natural language |

### Authentication
All endpoints (except signup and login) require a **Bearer token** in the Authorization header:
```
Authorization: Bearer <your_token>
```
In Swagger UI, click the green **Authorize** button at the top and enter your credentials.

---

## 📁 Project Structure

```
├── app/
│   ├── api/
│   │   ├── deps.py              # JWT dependency injection
│   │   └── routers/
│   │       ├── auth.py          # Signup, login endpoints
│   │       ├── resumes.py       # Resume CRUD endpoints
│   │       ├── jobs.py          # Job description CRUD endpoints
│   │       └── ai.py            # AI ranking, questions & search endpoints
│   ├── core/
│   │   ├── config.py            # Environment variable settings
│   │   └── security.py          # Password hashing & JWT creation
│   ├── db/
│   │   ├── database.py          # SQLAlchemy engine & session
│   │   └── models.py            # Database table definitions
│   ├── services/
│   │   ├── ai_service.py        # Gemini AI logic (ranking, questions, metadata)
│   │   ├── parser.py            # PDF/DOCX text extraction
│   │   └── vector_service.py    # ChromaDB vector indexing & search
│   ├── schemas.py               # Pydantic request/response models
│   └── main.py                  # FastAPI app entry point
├── .env.example                 # Environment variable template (safe to commit)
├── .gitignore                   # Protects secrets and junk files
├── Dockerfile                   # Container definition for the API
├── docker-compose.yml           # Multi-container setup (API + PostgreSQL)
└── requirements.txt             # Python dependencies
```
