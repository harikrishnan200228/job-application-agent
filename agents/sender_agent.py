"""
agents/sender_agent.py — Agent 3: Email Sender
Composes and sends (or drafts) the job application email via Gmail SMTP.
DRY_RUN=true (default) → previews the email without sending.
DRY_RUN=false → sends via Gmail App Password.
"""

import os
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from core.state import AgentState

logger = logging.getLogger(__name__)


def _build_email_draft(state: AgentState) -> str:
    """Compose the full email text for preview."""
    job = state.get("selected_job", {})
    cover_letter = state.get("cover_letter", "")
    tailored_resume = state.get("tailored_resume", "")
    candidate_name = state.get("candidate_name", "Candidate")
    candidate_email = state.get("candidate_email", "")

    hr_email = job.get("hr_email") or f"careers@{job.get('company', 'company').lower().replace(' ', '')}.com"
    subject = f"Application for {job.get('title', 'Position')} — {candidate_name}"

    body = f"""\
TO: {hr_email}
FROM: {candidate_email}
SUBJECT: {subject}
DATE: {datetime.now().strftime('%d %B %Y')}
{'─' * 60}

{cover_letter}

{'─' * 60}
ATTACHED: Tailored Resume (inline preview)
{'─' * 60}

{tailored_resume[:800]}...
[Full resume available on request / as attachment]
"""
    return body


def _send_gmail(
    to_email: str,
    subject: str,
    body: str,
    candidate_email: str,
) -> bool:
    """
    Send email via Gmail SMTP using App Password.
    Returns True on success.
    """
    gmail_user = os.getenv("GMAIL_USER", candidate_email)
    gmail_pass = os.getenv("GMAIL_APP_PASSWORD", "")

    if not gmail_pass:
        raise ValueError("GMAIL_APP_PASSWORD not set in environment.")

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = gmail_user
    msg["To"] = to_email

    # Plain text part
    msg.attach(MIMEText(body, "plain"))

    # HTML part (same content, light styling)
    html_body = f"""
    <html><body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
    <pre style="font-size:14px; white-space:pre-wrap;">{body}</pre>
    </body></html>
    """
    msg.attach(MIMEText(html_body, "html"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(gmail_user, gmail_pass)
        server.sendmail(gmail_user, to_email, msg.as_string())

    return True


def sender_agent(state: AgentState, send: bool = False) -> AgentState:
    """
    Agent 3 — Sender.
    
    Args:
        state: Current pipeline state.
        send:  If True, actually send email. If False, draft only.
               (Overrides DRY_RUN env var when called directly from UI.)
    
    Returns updated state with email_draft and email_status.
    """
    job = state.get("selected_job", {})
    candidate_name = state.get("candidate_name", "Candidate")
    candidate_email = state.get("candidate_email", "")
    errors = list(state.get("errors", []))

    if not job:
        logger.warning("[Sender] No selected_job — skipping send")
        return {**state, "email_status": "skipped", "current_step": "sender"}

    # Compose email draft
    email_draft = _build_email_draft(state)

    hr_email = job.get("hr_email") or f"careers@{job.get('company', 'company').lower().replace(' ', '')}.com"
    subject = f"Application for {job.get('title', 'Position')} — {candidate_name}"

    email_status = "drafted"

    # Determine whether to actually send
    dry_run_env = os.getenv("DRY_RUN", "true").lower() == "true"
    should_send = send and not dry_run_env or (send and bool(os.getenv("GMAIL_APP_PASSWORD")))

    if should_send:
        try:
            logger.info(f"[Sender] Sending email to {hr_email}")
            _send_gmail(
                to_email=hr_email,
                subject=subject,
                body=email_draft,
                candidate_email=candidate_email,
            )
            email_status = "sent"
            logger.info(f"[Sender] ✅ Email sent to {hr_email}")

        except Exception as e:
            logger.error(f"[Sender] Email failed: {e}")
            errors.append(f"Email send error: {str(e)}")
            email_status = "failed"
    else:
        logger.info("[Sender] DRY RUN — email drafted but not sent")
        email_status = "drafted"

    return {
        **state,
        "email_draft": email_draft,
        "email_status": email_status,
        "current_step": "sender",
        "errors": errors,
    }
