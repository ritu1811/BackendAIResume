"""
Vector Search Service
---------------------
Handles generating text embeddings using the Gemini API and storing/querying
them in a local ChromaDB vector database for semantic resume search.
"""

import chromadb
from chromadb.config import Settings as ChromaSettings
from app.core.config import settings
from google import genai

# ── ChromaDB client (persisted to disk so data survives restarts) ──────────
_chroma_client = chromadb.PersistentClient(
    path="./chroma_db",
    settings=ChromaSettings(anonymized_telemetry=False)
)

# One collection that stores all resume embeddings
_collection = _chroma_client.get_or_create_collection(
    name="resumes",
    metadata={"heuristic": "cosine"}   # Use cosine similarity for matching
)

# ── Gemini client for generating embeddings ────────────────────────────────
_gemini_client = None
if settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "your-gemini-api-key":
    _gemini_client = genai.Client(api_key=settings.GEMINI_API_KEY)


def _get_embedding(text: str) -> list[float]:
    """
    Generate a semantic embedding vector for a given text using Gemini.
    Falls back to a simple mock if the API key is not configured.
    """
    if not _gemini_client:
        # Fallback: return a dummy 768-dim zero vector (for local dev without API key)
        return [0.0] * 768

    try:
        result = _gemini_client.models.embed_content(
            model="models/text-embedding-004",
            contents=text,
        )
        return result.embeddings[0].values
    except Exception as e:
        print(f"[VectorService] Error generating embedding: {e}")
        return [0.0] * 768


def index_resume(resume_id: int, resume_text: str, metadata: dict) -> None:
    """
    Generate an embedding for a resume and store it in ChromaDB.
    This is called in the background after a resume is uploaded.

    Args:
        resume_id:   The database ID of the resume (used as the vector ID).
        resume_text: The full extracted text of the resume.
        metadata:    A dict of metadata to store alongside the vector
                     (e.g. candidate_name, candidate_email, title).
    """
    if not resume_text or not resume_text.strip():
        print(f"[VectorService] Skipping indexing for resume {resume_id}: empty text.")
        return

    embedding = _get_embedding(resume_text)

    # ChromaDB requires string IDs
    _collection.upsert(
        ids=[str(resume_id)],
        embeddings=[embedding],
        metadatas=[metadata],
        documents=[resume_text[:2000]]  # Store a snippet for reference
    )
    print(f"[VectorService] Resume {resume_id} indexed successfully.")


def search_resumes(query: str, top_k: int = 5) -> list[dict]:
    """
    Search for the most semantically similar resumes to a given query.

    Args:
        query: A natural language query, e.g. a job description or skill set.
        top_k: Number of top results to return.

    Returns:
        A list of dicts, each containing the resume_id, similarity distance,
        and stored metadata.
    """
    if _collection.count() == 0:
        return []

    query_embedding = _get_embedding(query)

    results = _collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, _collection.count()),
        include=["metadatas", "distances", "documents"]
    )

    output = []
    for i, doc_id in enumerate(results["ids"][0]):
        output.append({
            "resume_id": int(doc_id),
            "similarity_score": round(1 - results["distances"][0][i], 4),  # Convert distance to score
            "metadata": results["metadatas"][0][i],
            "snippet": results["documents"][0][i][:300] + "..." if results["documents"][0][i] else ""
        })

    return output


def delete_resume_from_index(resume_id: int) -> None:
    """
    Remove a resume's embedding from ChromaDB when it is deleted.

    Args:
        resume_id: The database ID of the resume to remove.
    """
    try:
        _collection.delete(ids=[str(resume_id)])
        print(f"[VectorService] Resume {resume_id} removed from vector index.")
    except Exception as e:
        print(f"[VectorService] Error deleting resume {resume_id} from index: {e}")
