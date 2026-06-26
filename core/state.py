"""
core/state.py — Shared state schema for all agents.
Every agent reads from and writes to this TypedDict.
"""

from typing import TypedDict, List, Optional, Any


class AgentState(TypedDict):
    # ── Input ──────────────────────────────────────────────────
    job_role: str                    # e.g. "AI/ML Engineer"
    location: str                    # e.g. "Chennai, India"
    master_resume: str               # Full resume text
    candidate_name: str
    candidate_email: str

    # ── Scout Agent output ────────────────────────────────────
    job_listings: List[dict]         # [{title, company, location, description, hr_email, match_score}]
    selected_job: Optional[dict]     # The job user picked

    # ── Tailor Agent output ───────────────────────────────────
    tailored_resume: str             # Resume customised for selected_job
    cover_letter: str                # Cover letter for selected_job

    # ── Sender Agent output ───────────────────────────────────
    email_draft: str                 # Full email text preview
    email_status: str                # "drafted" | "sent" | "failed"

    # ── Pipeline meta ─────────────────────────────────────────
    current_step: str                # "start" | "scout" | "tailor" | "sender" | "done"
    errors: List[str]
