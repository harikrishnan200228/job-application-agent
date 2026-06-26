"""
core/pipeline.py — LangGraph orchestrator.
Wires Scout → Tailor → Sender with conditional routing.
"""

import os
from langgraph.graph import StateGraph, END
from core.state import AgentState
from agents.scout_agent import scout_agent
from agents.tailor_agent import tailor_agent
from agents.sender_agent import sender_agent

# ── Default candidate profile (used by api.py) ────────────────
DEFAULT_CANDIDATE = {
    "name": os.getenv("CANDIDATE_NAME", "Harikrishnan S"),
    "email": os.getenv("CANDIDATE_EMAIL", "harikrishnan@gmail.com"),
    "phone": os.getenv("CANDIDATE_PHONE", "+91-0000000000"),
    "linkedin": os.getenv("CANDIDATE_LINKEDIN", "https://linkedin.com/in/harikrishnan"),
    "github": os.getenv("CANDIDATE_GITHUB", "https://github.com/harikrishnan200228"),
}

DEFAULT_RESUME = """
HARIKRISHNAN S
AI/ML Engineer | Kerala, India | harikrishnan@gmail.com
GitHub: harikrishnan200228 | LinkedIn: linkedin.com/in/harikrishnan

PROFESSIONAL SUMMARY
AI/ML Engineer with 1+ year of experience building production-grade LLM applications,
RAG pipelines, and agentic AI systems. Specialized in LangChain, Groq API, FastAPI,
and Streamlit.

EXPERIENCE
AI/ML Engineer — Tranetech Software Solutions (UL Cyberpark, Calicut)
• Built multi-tool agentic clinical discharge summary system using LangChain + Groq/Llama
• Developed RAG-powered portfolio chatbot with ChromaDB + HuggingFace embeddings
• Deployed ML models via FastAPI with real-time inference endpoints

SKILLS
Python, LangChain, LangGraph, Groq API, FastAPI, Streamlit, ChromaDB,
HuggingFace, Playwright, Docker, Git
""".strip()


# ── Routing logic ─────────────────────────────────────────────
def route_after_scout(state: AgentState) -> str:
    """Skip tailor+sender if no jobs found."""
    if not state.get("job_listings"):
        return "end"
    return "tailor"


def route_after_tailor(state: AgentState) -> str:
    """Skip sender if tailor failed."""
    if state.get("errors") and not state.get("tailored_resume"):
        return "end"
    return "sender"


# ── Build graph ───────────────────────────────────────────────
def build_pipeline() -> StateGraph:
    graph = StateGraph(AgentState)

    graph.add_node("scout", scout_agent)
    graph.add_node("tailor", tailor_agent)
    graph.add_node("sender", sender_agent)

    graph.set_entry_point("scout")

    graph.add_conditional_edges("scout", route_after_scout, {
        "tailor": "tailor",
        "end": END,
    })
    graph.add_conditional_edges("tailor", route_after_tailor, {
        "sender": "sender",
        "end": END,
    })
    graph.add_edge("sender", END)

    return graph.compile()


# ── Public helper (used by api.py) ────────────────────────────
def run_pipeline(
    search_query: str = "AI ML Engineer Chennai",
    max_jobs: int = 3,
    candidate_profile: dict = None,
    base_resume: str = None,
) -> dict:
    """Run the full pipeline and return final state."""
    if candidate_profile is None:
        candidate_profile = DEFAULT_CANDIDATE
    if base_resume is None:
        base_resume = DEFAULT_RESUME

    role, *loc_parts = search_query.split()
    location = " ".join(loc_parts) if loc_parts else "India"

    initial_state: AgentState = {
        "job_role": search_query,
        "location": location,
        "master_resume": base_resume,
        "candidate_name": candidate_profile.get("name", "Candidate"),
        "candidate_email": candidate_profile.get("email", ""),
        "job_listings": [],
        "selected_job": None,
        "tailored_resume": "",
        "cover_letter": "",
        "email_draft": "",
        "email_status": "",
        "current_step": "start",
        "errors": [],
    }

    pipeline = build_pipeline()
    result = pipeline.invoke(initial_state)
    return result
