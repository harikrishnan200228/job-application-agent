"""
agents/tailor_agent.py — Agent 2: Resume & Cover Letter Tailor
Uses Groq LLaMA3-70B to tailor the master resume and write
a cover letter specifically for the selected job.
"""

import os
import logging
from core.state import AgentState

logger = logging.getLogger(__name__)


def _get_llm():
    """Return a Groq-backed ChatGroq LLM."""
    from langchain_groq import ChatGroq
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not set. Add it in the sidebar or .env file.")
    return ChatGroq(
        model="llama3-70b-8192",
        temperature=0.3,
        max_tokens=2048,
        api_key=api_key,
    )


def _tailor_resume(llm, master_resume: str, job: dict, candidate_name: str) -> str:
    """Ask LLM to rewrite resume targeting this specific job."""
    from langchain_core.messages import HumanMessage, SystemMessage

    system = (
        "You are an expert ATS-optimised resume writer. "
        "Your job is to tailor the candidate's resume to match the job description exactly. "
        "Mirror keywords from the JD naturally. Keep it truthful — only rearrange/emphasise existing skills. "
        "Output clean plain text resume only. No commentary."
    )

    user = f"""
CANDIDATE: {candidate_name}

JOB TITLE: {job['title']}
COMPANY: {job['company']}
JOB DESCRIPTION:
{job['description']}

MASTER RESUME:
{master_resume}

Task: Rewrite the resume to best match this job. 
- Mirror exact keywords from the JD
- Reorder bullet points so most relevant experience comes first
- Add any matching skills from the JD that exist in the resume but weren't highlighted
- Keep the same sections (Summary, Experience, Projects, Skills, Education)
- Output the full tailored resume as clean plain text
"""
    messages = [SystemMessage(content=system), HumanMessage(content=user)]
    response = llm.invoke(messages)
    return response.content.strip()


def _write_cover_letter(llm, tailored_resume: str, job: dict, candidate_name: str, candidate_email: str) -> str:
    """Ask LLM to write a personalised cover letter."""
    from langchain_core.messages import HumanMessage, SystemMessage

    system = (
        "You are a professional cover letter writer. "
        "Write concise, compelling cover letters (3 paragraphs max). "
        "Be specific, not generic. No clichés. Output letter text only."
    )

    user = f"""
Write a professional cover letter for:

CANDIDATE: {candidate_name} ({candidate_email})
APPLYING FOR: {job['title']} at {job['company']}
LOCATION: {job['location']}

JOB DESCRIPTION:
{job['description']}

CANDIDATE RESUME SUMMARY (for reference):
{tailored_resume[:1500]}

Instructions:
- Para 1: Why this role + company specifically (reference JD details)
- Para 2: 2-3 concrete achievements that match the JD requirements  
- Para 3: Call to action
- Sign off with candidate name
- Keep it under 300 words
- Start with "Dear Hiring Manager,"
"""
    messages = [SystemMessage(content=system), HumanMessage(content=user)]
    response = llm.invoke(messages)
    return response.content.strip()


def _fallback_tailor(master_resume: str, job: dict, candidate_name: str, candidate_email: str):
    """Return a simple template when no LLM key is available."""
    tailored = f"""[TAILORED FOR: {job['title']} at {job['company']}]

{master_resume}

KEY MATCH HIGHLIGHTS (for {job['title']}):
• Experience directly relevant to: {job['description'][:200]}...
"""
    cover = f"""Dear Hiring Manager,

I am writing to express my strong interest in the {job['title']} position at {job['company']}.

With my background in AI/ML engineering, LangChain, Groq API, and production LLM systems, 
I am well-positioned to contribute immediately to your team.

I would welcome the opportunity to discuss how my experience aligns with your needs.

Best regards,
{candidate_name}
{candidate_email}
"""
    return tailored, cover


def tailor_agent(state: AgentState) -> AgentState:
    """
    Agent 2 — Tailor.
    Generates a tailored resume + cover letter for the selected job.
    """
    job = state.get("selected_job")
    master_resume = state.get("master_resume", "")
    candidate_name = state.get("candidate_name", "Candidate")
    candidate_email = state.get("candidate_email", "")
    errors = list(state.get("errors", []))

    if not job:
        logger.warning("[Tailor] No selected_job in state — skipping")
        return {**state, "current_step": "tailor", "errors": errors + ["No job selected"]}

    logger.info(f"[Tailor] Tailoring for: {job['title']} at {job['company']}")

    try:
        llm = _get_llm()
        tailored_resume = _tailor_resume(llm, master_resume, job, candidate_name)
        cover_letter = _write_cover_letter(llm, tailored_resume, job, candidate_name, candidate_email)
        logger.info("[Tailor] ✅ LLM tailoring complete")

    except Exception as e:
        logger.warning(f"[Tailor] LLM failed ({e}) — using fallback template")
        errors.append(f"Tailor LLM error: {str(e)}")
        tailored_resume, cover_letter = _fallback_tailor(
            master_resume, job, candidate_name, candidate_email
        )

    return {
        **state,
        "tailored_resume": tailored_resume,
        "cover_letter": cover_letter,
        "current_step": "tailor",
        "errors": errors,
    }
