"""
agents/scout_agent.py — Agent 1: Job Scout
Searches for job listings. Uses Playwright for live scraping;
falls back to realistic mock data when scraping isn't available.
"""

import os
import re
import logging
from typing import List
from core.state import AgentState

logger = logging.getLogger(__name__)

# ── Demo / mock jobs (used when scraper can't run) ────────────
DEMO_JOBS = [
    {
        "title": "AI/ML Engineer",
        "company": "Zoho Corporation",
        "location": "Chennai, India",
        "description": (
            "Build and deploy machine learning models for enterprise SaaS products. "
            "Experience with LLMs, LangChain, Python, and REST APIs required. "
            "Work on NLP pipelines, RAG systems, and AI-powered automation tools."
        ),
        "hr_email": "careers@zoho.com",
        "apply_url": "https://careers.zoho.com",
        "match_score": 92,
    },
    {
        "title": "Machine Learning Engineer",
        "company": "Freshworks",
        "location": "Chennai, India",
        "description": (
            "Design ML systems for customer experience products. "
            "Strong Python, PyTorch, FastAPI, and cloud deployment skills needed. "
            "Experience with LLM fine-tuning and vector databases a plus."
        ),
        "hr_email": "talent@freshworks.com",
        "apply_url": "https://careers.freshworks.com",
        "match_score": 85,
    },
    {
        "title": "GenAI Engineer",
        "company": "Infosys",
        "location": "Chennai, India",
        "description": (
            "Develop Generative AI solutions using LangChain, LangGraph, and Groq. "
            "Build RAG pipelines, agentic systems, and LLM-powered APIs. "
            "Streamlit dashboards and FastAPI experience preferred."
        ),
        "hr_email": "genai-hiring@infosys.com",
        "apply_url": "https://infosys.com/careers",
        "match_score": 96,
    },
    {
        "title": "NLP / LLM Engineer",
        "company": "Chargebee",
        "location": "Chennai, India",
        "description": (
            "Build NLP features for subscription management platform. "
            "LLM prompting, embeddings, ChromaDB, and HuggingFace experience needed. "
            "Python, Docker, and microservices architecture knowledge required."
        ),
        "hr_email": "engineering@chargebee.com",
        "apply_url": "https://chargebee.com/careers",
        "match_score": 78,
    },
    {
        "title": "AI Engineer",
        "company": "Uniphore",
        "location": "Chennai, India",
        "description": (
            "Work on conversational AI and voice intelligence products. "
            "Experience with agentic AI, LangChain, speech models, and Python required. "
            "FastAPI, Streamlit, and cloud deployment skills a bonus."
        ),
        "hr_email": "jobs@uniphore.com",
        "apply_url": "https://uniphore.com/careers",
        "match_score": 81,
    },
]


def _score_job(job: dict, resume: str) -> int:
    """Simple keyword-based match scoring (0-100)."""
    if job.get("match_score"):
        return job["match_score"]

    resume_lower = resume.lower()
    desc_lower = (job.get("description", "") + " " + job.get("title", "")).lower()

    keywords = [
        "python", "langchain", "langgraph", "llm", "rag", "fastapi",
        "streamlit", "groq", "chromadb", "huggingface", "ai", "ml",
        "machine learning", "nlp", "pytorch", "docker", "api",
    ]

    resume_hits = sum(1 for kw in keywords if kw in resume_lower)
    desc_hits = sum(1 for kw in keywords if kw in desc_lower)
    overlap = sum(1 for kw in keywords if kw in resume_lower and kw in desc_lower)

    base = min(100, int((overlap / max(desc_hits, 1)) * 100))
    return max(40, base)


def _scrape_with_playwright(job_role: str, location: str) -> List[dict]:
    """
    Attempt live scraping using Playwright.
    Returns empty list if playwright isn't installed / times out.
    """
    try:
        from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
    except ImportError:
        logger.info("Playwright not installed — using mock data")
        return []

    jobs = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()

            query = f"{job_role} {location}".replace(" ", "%20")
            url = f"https://www.naukri.com/jobs-in-{location.split(',')[0].lower().replace(' ', '-')}?k={query}"

            page.goto(url, timeout=15000)
            page.wait_for_selector(".jobTuple", timeout=10000)

            cards = page.query_selector_all(".jobTuple")[:5]
            for card in cards:
                title_el = card.query_selector(".title")
                company_el = card.query_selector(".companyInfo .subTitle")
                loc_el = card.query_selector(".location")
                desc_el = card.query_selector(".job-description")

                jobs.append({
                    "title": title_el.inner_text() if title_el else job_role,
                    "company": company_el.inner_text() if company_el else "Company",
                    "location": loc_el.inner_text() if loc_el else location,
                    "description": desc_el.inner_text() if desc_el else "",
                    "hr_email": None,
                    "apply_url": page.url,
                    "match_score": None,
                })

            browser.close()
    except Exception as e:
        logger.warning(f"Playwright scrape failed: {e} — falling back to demo data")
        return []

    return jobs


def scout_agent(state: AgentState) -> AgentState:
    """
    Agent 1 — Scout.
    Finds job listings for the given role + location.
    Strategy: try live scrape → fall back to mock data.
    """
    job_role = state.get("job_role", "AI/ML Engineer")
    location = state.get("location", "Chennai, India")
    master_resume = state.get("master_resume", "")

    logger.info(f"[Scout] Searching: {job_role} in {location}")

    # 1. Try live scraping
    jobs = _scrape_with_playwright(job_role, location)

    # 2. Fall back to demo data
    if not jobs:
        logger.info("[Scout] Using demo job data")
        jobs = DEMO_JOBS.copy()

    # 3. Filter by location keyword
    loc_keyword = location.split(",")[0].lower()
    filtered = [
        j for j in jobs
        if loc_keyword in j.get("location", "").lower()
        or loc_keyword in j.get("description", "").lower()
    ]
    if not filtered:
        filtered = jobs  # Don't return empty

    # 4. Score and sort
    for job in filtered:
        job["match_score"] = _score_job(job, master_resume)
    filtered.sort(key=lambda j: j["match_score"], reverse=True)

    logger.info(f"[Scout] Found {len(filtered)} jobs")

    return {
        **state,
        "job_listings": filtered,
        "current_step": "scout",
    }
