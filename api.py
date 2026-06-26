"""
FastAPI Backend
Exposes the multi-agent pipeline as REST endpoints.
The Streamlit UI calls these endpoints.
"""
import os
import sys
import logging
from typing import Optional, List
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

sys.path.insert(0, os.path.dirname(__file__))

from core.pipeline import run_pipeline, DEFAULT_CANDIDATE, DEFAULT_RESUME

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Job Application Agent API",
    description="Multi-agent system: Scraper → Tailor → Email Sender",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory job store (use Redis/DB in production)
job_store: dict = {}


# ── Request / Response models ──────────────────────────────────────────────────

class PipelineRequest(BaseModel):
    search_query: str = "AI ML Engineer Chennai"
    max_jobs: int = 3
    candidate_name: Optional[str] = "Harikrishnan S"
    candidate_email: Optional[str] = ""
    custom_resume: Optional[str] = None
    dry_run: bool = True


class JobListingOut(BaseModel):
    title: str
    company: str
    location: str
    hr_email: Optional[str]
    match_score: Optional[float]


class ApplicationDraftOut(BaseModel):
    job_title: str
    company: str
    subject_line: str
    cover_letter: str
    tailored_resume: str
    email_body: str


class PipelineResponse(BaseModel):
    status: str
    search_query: str
    jobs_found: int
    drafts_created: int
    emails_sent: int
    emails_failed: int
    job_listings: List[JobListingOut]
    application_drafts: List[ApplicationDraftOut]
    sent_emails: List[dict]
    logs: List[str]
    error: Optional[str]


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {
        "service": "Job Application Agent",
        "version": "1.0.0",
        "agents": ["scraper", "tailor", "email"],
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "ok", "groq_key_set": bool(os.getenv("GROQ_API_KEY"))}


@app.post("/run", response_model=PipelineResponse)
def run_agent_pipeline(req: PipelineRequest):
    """
    Run the full Scraper → Tailor → Email pipeline synchronously.
    Returns all intermediate outputs so the UI can display each agent's work.
    """
    # Override DRY_RUN env var based on request
    os.environ["DRY_RUN"] = "true" if req.dry_run else "false"

    candidate_profile = {**DEFAULT_CANDIDATE}
    if req.candidate_name:
        candidate_profile["name"] = req.candidate_name
    if req.candidate_email:
        candidate_profile["email"] = req.candidate_email

    try:
        state = run_pipeline(
            search_query=req.search_query,
            max_jobs=req.max_jobs,
            candidate_profile=candidate_profile,
            base_resume=req.custom_resume or DEFAULT_RESUME,
        )
    except Exception as e:
        logger.error(f"Pipeline error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

    job_listings_out = [
        JobListingOut(
            title=j.get("title", ""),
            company=j.get("company", ""),
            location=j.get("location", ""),
            hr_email=j.get("hr_email"),
            match_score=j.get("match_score"),
        )
        for j in state.get("job_listings", [])
    ]

    drafts_out = [
        ApplicationDraftOut(
            job_title=d["job"]["title"],
            company=d["job"]["company"],
            subject_line=d["subject_line"],
            cover_letter=d["cover_letter"],
            tailored_resume=d["tailored_resume"],
            email_body=d["email_body"],
        )
        for d in state.get("application_drafts", [])
    ]

    return PipelineResponse(
        status="success" if not state.get("error") else "error",
        search_query=req.search_query,
        jobs_found=len(state.get("job_listings", [])),
        drafts_created=len(state.get("application_drafts", [])),
        emails_sent=len(state.get("sent_emails", [])),
        emails_failed=len(state.get("failed_emails", [])),
        job_listings=job_listings_out,
        application_drafts=drafts_out,
        sent_emails=state.get("sent_emails", []),
        logs=state.get("logs", []),
        error=state.get("error"),
    )


@app.get("/agents/status")
def agents_status():
    """Show which agents are configured and ready."""
    return {
        "scraper": {"status": "ready", "mode": "playwright + fallback mock"},
        "tailor": {
            "status": "ready" if os.getenv("GROQ_API_KEY") else "needs GROQ_API_KEY",
            "model": "llama3-70b-8192",
        },
        "email": {
            "status": "dry_run" if os.getenv("DRY_RUN", "true") == "true" else "live",
            "smtp": "gmail",
        },
    }


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("FASTAPI_PORT", 8000))
    uvicorn.run("api:app", host="0.0.0.0", port=port, reload=True)
