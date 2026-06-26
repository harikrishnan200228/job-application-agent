"""
app.py — Multi-Agent Job Application System
Streamlit UI — Premium dark design with glassmorphism + animated pipeline
Run with: streamlit run ui/app.py
"""

import streamlit as st
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from dotenv import load_dotenv
load_dotenv()

from agents.scout_agent import scout_agent, DEMO_JOBS
from agents.tailor_agent import tailor_agent
from agents.sender_agent import sender_agent

# ── Page config ───────────────────────────────────────────────
st.set_page_config(
    page_title="JobAgent AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

/* ── GLOBAL RESET ── */
*, *::before, *::after { box-sizing: border-box; }

html, body, [data-testid="stAppViewContainer"] {
  background: #07080f !important;
  font-family: 'Inter', sans-serif !important;
}

[data-testid="stAppViewContainer"] > .main {
  background: #07080f !important;
}

[data-testid="stSidebar"] {
  background: #0c0d18 !important;
  border-right: 1px solid #1a1d35 !important;
}

/* hide streamlit branding */
#MainMenu, footer, header { visibility: hidden; }

/* ── SIDEBAR STYLING ── */
[data-testid="stSidebar"] .stMarkdown h2 {
  color: #a78bfa !important;
  font-size: 13px !important;
  font-weight: 700 !important;
  letter-spacing: 0.12em !important;
  text-transform: uppercase !important;
  margin-bottom: 4px !important;
}
[data-testid="stSidebar"] .stMarkdown h3 {
  color: #64748b !important;
  font-size: 11px !important;
  font-weight: 600 !important;
  letter-spacing: 0.1em !important;
  text-transform: uppercase !important;
  margin: 16px 0 6px !important;
}
[data-testid="stSidebar"] label {
  color: #94a3b8 !important;
  font-size: 13px !important;
}
[data-testid="stSidebar"] input {
  background: #111827 !important;
  border: 1px solid #1e293b !important;
  color: #e2e8f0 !important;
  border-radius: 8px !important;
}
[data-testid="stSidebar"] input:focus {
  border-color: #6d28d9 !important;
  box-shadow: 0 0 0 2px rgba(109,40,217,0.2) !important;
}

/* ── PIPELINE STATUS in sidebar ── */
.pipeline-status {
  background: #0f1120;
  border: 1px solid #1a1d35;
  border-radius: 12px;
  padding: 14px 16px;
  margin: 8px 0;
}
.pipeline-row {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px 0;
  font-size: 13px;
  color: #475569;
  border-bottom: 1px solid #1a1d35;
}
.pipeline-row:last-child { border-bottom: none; }
.pipeline-row.active { color: #a78bfa; }
.pipeline-row.done { color: #4ade80; }
.pipeline-dot {
  width: 8px; height: 8px;
  border-radius: 50%;
  background: #1e293b;
  flex-shrink: 0;
}
.pipeline-row.active .pipeline-dot {
  background: #7c3aed;
  box-shadow: 0 0 6px #7c3aed;
}
.pipeline-row.done .pipeline-dot { background: #16a34a; }

/* ── HERO HEADER ── */
.hero {
  background: linear-gradient(135deg, #0f0c29 0%, #110f3a 40%, #0d1a3a 100%);
  border: 1px solid #1e1b4b;
  border-radius: 20px;
  padding: 2.5rem 3rem;
  margin-bottom: 2rem;
  position: relative;
  overflow: hidden;
}
.hero::before {
  content: '';
  position: absolute;
  top: -60px; right: -60px;
  width: 240px; height: 240px;
  background: radial-gradient(circle, rgba(109,40,217,0.18) 0%, transparent 70%);
  border-radius: 50%;
}
.hero::after {
  content: '';
  position: absolute;
  bottom: -40px; left: 20%;
  width: 160px; height: 160px;
  background: radial-gradient(circle, rgba(59,130,246,0.12) 0%, transparent 70%);
  border-radius: 50%;
}
.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: rgba(109,40,217,0.15);
  border: 1px solid rgba(109,40,217,0.4);
  color: #a78bfa;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  padding: 5px 12px;
  border-radius: 20px;
  margin-bottom: 16px;
}
.hero h1 {
  font-size: clamp(28px, 4vw, 42px);
  font-weight: 800;
  color: #fff;
  margin: 0 0 10px;
  line-height: 1.15;
  letter-spacing: -0.02em;
}
.hero h1 span {
  background: linear-gradient(90deg, #a78bfa, #60a5fa);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}
.hero p {
  color: #64748b;
  font-size: 15px;
  margin: 0;
  line-height: 1.6;
}
.hero-chips {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-top: 18px;
}
.hero-chip {
  background: rgba(255,255,255,0.04);
  border: 1px solid #1e293b;
  color: #64748b;
  font-size: 12px;
  font-weight: 500;
  padding: 4px 12px;
  border-radius: 20px;
}

/* ── PIPELINE TRACKER (main) ── */
.pipeline-track {
  display: flex;
  align-items: center;
  gap: 0;
  margin: 0 0 2rem;
  padding: 20px 24px;
  background: #0c0d18;
  border: 1px solid #1a1d35;
  border-radius: 16px;
}
.pt-step {
  display: flex;
  align-items: center;
  gap: 10px;
  flex: 1;
}
.pt-circle {
  width: 36px; height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 700;
  flex-shrink: 0;
  background: #111827;
  border: 2px solid #1e293b;
  color: #334155;
  transition: all 0.4s;
}
.pt-circle.active {
  background: #1e1b4b;
  border-color: #7c3aed;
  color: #a78bfa;
  box-shadow: 0 0 12px rgba(124,58,237,0.3);
}
.pt-circle.done {
  background: #14532d;
  border-color: #16a34a;
  color: #4ade80;
}
.pt-info { flex: 1; }
.pt-label {
  font-size: 12px;
  font-weight: 700;
  color: #334155;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}
.pt-label.active { color: #a78bfa; }
.pt-label.done { color: #4ade80; }
.pt-sub {
  font-size: 11px;
  color: #1e293b;
  margin-top: 2px;
}
.pt-sub.active { color: #6d28d9; }
.pt-connector {
  width: 40px;
  height: 2px;
  background: #1a1d35;
  flex-shrink: 0;
  margin: 0 4px;
  border-radius: 2px;
}
.pt-connector.done { background: #166534; }

/* ── RESUME EXPANDER ── */
[data-testid="stExpander"] {
  background: #0c0d18 !important;
  border: 1px solid #1a1d35 !important;
  border-radius: 14px !important;
  margin-bottom: 20px !important;
}
[data-testid="stExpander"] summary {
  color: #94a3b8 !important;
  font-size: 14px !important;
  font-weight: 600 !important;
}
[data-testid="stExpander"] textarea {
  background: #07080f !important;
  border: 1px solid #1a1d35 !important;
  color: #cbd5e1 !important;
  font-family: 'JetBrains Mono', monospace !important;
  font-size: 12px !important;
  border-radius: 10px !important;
}

/* ── AGENT ACTION CARD ── */
.agent-action {
  background: #0c0d18;
  border: 1px solid #1a1d35;
  border-radius: 16px;
  padding: 20px 24px;
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 16px;
  transition: border-color 0.3s;
}
.agent-action.active { border-color: #4f46e5; }
.agent-action.done { border-color: #16a34a; background: #0a1a10; }

.aa-icon {
  width: 48px; height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
  flex-shrink: 0;
  background: #111827;
  border: 1px solid #1e293b;
}
.agent-action.active .aa-icon { background: #1e1b4b; border-color: #4f46e5; }
.agent-action.done .aa-icon { background: #14532d; border-color: #166534; }

.aa-body { flex: 1; }
.aa-title {
  font-size: 15px;
  font-weight: 700;
  color: #f1f5f9;
  margin-bottom: 3px;
}
.aa-desc { font-size: 13px; color: #475569; }
.agent-action.active .aa-desc { color: #818cf8; }

.aa-badge {
  display: inline-block;
  padding: 3px 10px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}
.badge-wait { background: #111827; color: #334155; border: 1px solid #1e293b; }
.badge-ready { background: #1e1b4b; color: #818cf8; border: 1px solid #3730a3; }
.badge-done { background: #14532d; color: #4ade80; border: 1px solid #166534; }

/* ── JOB CARDS ── */
.jobs-grid { display: flex; flex-direction: column; gap: 10px; margin-bottom: 20px; }

.job-card {
  background: #0c0d18;
  border: 1px solid #1a1d35;
  border-radius: 14px;
  padding: 16px 20px;
  transition: all 0.25s;
  cursor: pointer;
  position: relative;
  overflow: hidden;
}
.job-card::before {
  content: '';
  position: absolute;
  left: 0; top: 0; bottom: 0;
  width: 3px;
  background: transparent;
  border-radius: 3px 0 0 3px;
  transition: background 0.25s;
}
.job-card:hover { border-color: #312e81; }
.job-card:hover::before { background: #4f46e5; }
.job-card.selected {
  border-color: #4f46e5;
  background: #0f0e2a;
}
.job-card.selected::before { background: #7c3aed; }

.jc-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 6px;
}
.jc-title {
  font-size: 15px;
  font-weight: 700;
  color: #f1f5f9;
  line-height: 1.3;
}
.jc-company {
  font-size: 13px;
  color: #64748b;
  margin-bottom: 6px;
}
.jc-desc {
  font-size: 12px;
  color: #334155;
  line-height: 1.6;
}
.score-pill {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 3px 10px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 700;
  flex-shrink: 0;
  white-space: nowrap;
}
.score-high { background: #14532d; color: #4ade80; border: 1px solid #166534; }
.score-mid  { background: #422006; color: #fb923c; border: 1px solid #7c2d12; }
.score-low  { background: #450a0a; color: #f87171; border: 1px solid #991b1b; }

/* ── RESULT TABS ── */
[data-testid="stTabs"] [role="tablist"] {
  background: #0c0d18 !important;
  border: 1px solid #1a1d35 !important;
  border-radius: 10px !important;
  padding: 4px !important;
  gap: 4px !important;
}
[data-testid="stTabs"] [role="tab"] {
  color: #475569 !important;
  font-size: 13px !important;
  font-weight: 600 !important;
  border-radius: 8px !important;
  padding: 6px 16px !important;
}
[data-testid="stTabs"] [aria-selected="true"] {
  background: #1e1b4b !important;
  color: #a78bfa !important;
}

/* ── RESULT BOX ── */
.result-box {
  background: #070810;
  border: 1px solid #1a1d35;
  border-radius: 12px;
  padding: 20px;
  font-family: 'JetBrains Mono', monospace;
  font-size: 12.5px;
  line-height: 1.8;
  color: #94a3b8;
  white-space: pre-wrap;
  max-height: 420px;
  overflow-y: auto;
  margin: 12px 0;
}
.result-box::-webkit-scrollbar { width: 4px; }
.result-box::-webkit-scrollbar-track { background: transparent; }
.result-box::-webkit-scrollbar-thumb { background: #1e293b; border-radius: 4px; }

/* ── EMAIL PREVIEW ── */
.email-preview {
  background: #070810;
  border: 1px solid #1a1d35;
  border-radius: 12px;
  overflow: hidden;
  margin: 12px 0;
}
.email-preview-header {
  background: #0c0d18;
  border-bottom: 1px solid #1a1d35;
  padding: 12px 20px;
  display: flex;
  align-items: center;
  gap: 8px;
}
.email-dot {
  width: 10px; height: 10px;
  border-radius: 50%;
}
.email-preview-body {
  padding: 20px;
  font-family: 'JetBrains Mono', monospace;
  font-size: 12px;
  color: #64748b;
  line-height: 1.8;
  white-space: pre-wrap;
  max-height: 360px;
  overflow-y: auto;
}

/* ── SUCCESS CARD ── */
.success-card {
  background: linear-gradient(135deg, #0a1a10, #0a1020);
  border: 1px solid #166534;
  border-radius: 20px;
  padding: 32px;
  text-align: center;
  margin: 16px 0;
}
.success-card h2 { color: #4ade80; font-size: 28px; margin-bottom: 8px; }
.success-card p { color: #64748b; font-size: 14px; margin-bottom: 20px; }
.success-stat {
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  background: #0f1a14;
  border: 1px solid #166534;
  border-radius: 12px;
  padding: 12px 24px;
  margin: 6px;
}
.success-stat-val { font-size: 20px; font-weight: 800; color: #4ade80; }
.success-stat-lbl { font-size: 11px; color: #475569; text-transform: uppercase; letter-spacing: 0.06em; margin-top: 2px; }

/* ── BUTTONS ── */
[data-testid="stButton"] button {
  border-radius: 10px !important;
  font-weight: 600 !important;
  font-size: 13px !important;
  transition: all 0.2s !important;
}
[data-testid="stButton"] button[kind="primary"] {
  background: linear-gradient(135deg, #4f46e5, #7c3aed) !important;
  border: none !important;
  color: white !important;
  box-shadow: 0 4px 14px rgba(124,58,237,0.3) !important;
}
[data-testid="stButton"] button[kind="primary"]:hover {
  box-shadow: 0 6px 20px rgba(124,58,237,0.5) !important;
  transform: translateY(-1px) !important;
}
[data-testid="stButton"] button[kind="secondary"] {
  background: #111827 !important;
  border: 1px solid #1e293b !important;
  color: #94a3b8 !important;
}

/* ── SECTION HEADER ── */
.section-hdr {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 28px 0 16px;
}
.section-hdr-line {
  flex: 1;
  height: 1px;
  background: linear-gradient(90deg, #1a1d35, transparent);
}
.section-hdr-text {
  font-size: 11px;
  font-weight: 700;
  color: #334155;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  white-space: nowrap;
}

/* ── DIVIDER ── */
hr { border-color: #1a1d35 !important; }

/* ── SPINNER ── */
[data-testid="stSpinner"] { color: #818cf8 !important; }

/* ── ERROR/WARNING/SUCCESS ── */
[data-testid="stAlert"] {
  border-radius: 10px !important;
  font-size: 13px !important;
}

/* ── DOWNLOAD BUTTON ── */
[data-testid="stDownloadButton"] button {
  background: #111827 !important;
  border: 1px solid #1e293b !important;
  color: #94a3b8 !important;
  border-radius: 10px !important;
  font-size: 13px !important;
  font-weight: 600 !important;
  width: 100% !important;
}
[data-testid="stDownloadButton"] button:hover {
  border-color: #4f46e5 !important;
  color: #a78bfa !important;
}
</style>
""", unsafe_allow_html=True)

# ── State init ────────────────────────────────────────────────
def init_state():
    defaults = {
        "step": 0,
        "job_listings": [],
        "selected_job": None,
        "agent_state": None,
        "errors": [],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

# ══════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## ⚙️ Configuration")

    st.markdown("### 👤 Your Details")
    candidate_name  = st.text_input("Full Name",    value="Harikrishnan S",         key="name")
    candidate_email = st.text_input("Email",        value="harikrishnan@gmail.com", key="email")

    st.markdown("### 🔍 Job Search")
    job_role = st.text_input("Target Role", value="AI/ML Engineer", key="role")
    location = st.selectbox("Location", [
        "Chennai, India", "Bengaluru, India",
        "Kochi, India",   "Hyderabad, India", "Mumbai, India",
    ], key="location")

    st.markdown("### 🔑 API Keys")
    groq_key   = st.text_input("Groq API Key",       type="password", value=os.getenv("GROQ_API_KEY", ""),        help="Free at console.groq.com")
    gmail_user = st.text_input("Gmail Address",                        value=os.getenv("GMAIL_USER", ""),           key="gmail_user")
    gmail_pass = st.text_input("Gmail App Password",  type="password", value=os.getenv("GMAIL_APP_PASSWORD", ""),  help="Google Account → Security → App Passwords")

    if groq_key:   os.environ["GROQ_API_KEY"]        = groq_key
    if gmail_user: os.environ["GMAIL_USER"]           = gmail_user
    if gmail_pass: os.environ["GMAIL_APP_PASSWORD"]   = gmail_pass

    st.divider()

    # Pipeline status sidebar widget
    step = st.session_state.step
    r1 = "done" if step >= 1 else ("active" if step == 0 else "")
    r2 = "done" if step >= 3 else ("active" if step >= 1 else "")
    r3 = "done" if step >= 5 else ("active" if step >= 3 else "")

    st.markdown(f"""
    <div class="pipeline-status">
      <div class="pipeline-row {r1}">
        <div class="pipeline-dot"></div>
        <span>{'✓' if step>=1 else '🔍'} Agent 1 — Scout</span>
      </div>
      <div class="pipeline-row {r2}">
        <div class="pipeline-dot"></div>
        <span>{'✓' if step>=3 else '✍'} Agent 2 — Tailor</span>
      </div>
      <div class="pipeline-row {r3}">
        <div class="pipeline-dot"></div>
        <span>{'✓' if step>=5 else '📧'} Agent 3 — Sender</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🔄 Reset Pipeline", use_container_width=True):
        for k in ["step","job_listings","selected_job","agent_state","errors"]:
            st.session_state[k] = (0 if k == "step" else ([] if k in ["job_listings","errors"] else None))
        st.rerun()

# ══════════════════════════════════════════════════════════════
# HERO HEADER
# ══════════════════════════════════════════════════════════════
st.markdown(f"""
<div class="hero">
  <div class="hero-badge">🤖 Multi-Agent AI System</div>
  <h1>JobAgent <span>AI</span></h1>
  <p>Autonomous pipeline that scouts jobs, tailors your resume with LLaMA3-70B,<br>and sends your application — all in one click.</p>
  <div class="hero-chips">
    <span class="hero-chip">LangGraph</span>
    <span class="hero-chip">Groq LLaMA3-70B</span>
    <span class="hero-chip">Playwright</span>
    <span class="hero-chip">FastAPI</span>
    <span class="hero-chip">Gmail SMTP</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Pipeline Progress Tracker ─────────────────────────────────
step = st.session_state.step
c1 = "done" if step >= 1 else ("active" if step == 0 else "")
c2 = "done" if step >= 3 else ("active" if 1 <= step < 3 else "")
c3 = "done" if step >= 5 else ("active" if 3 <= step < 5 else "")
conn1 = "done" if step >= 1 else ""
conn2 = "done" if step >= 3 else ""

st.markdown(f"""
<div class="pipeline-track">
  <div class="pt-step">
    <div class="pt-circle {c1}">{'✓' if step>=1 else '1'}</div>
    <div class="pt-info">
      <div class="pt-label {c1}">Scout</div>
      <div class="pt-sub {c1}">Find jobs</div>
    </div>
  </div>
  <div class="pt-connector {conn1}"></div>
  <div class="pt-step">
    <div class="pt-circle {c2}">{'✓' if step>=3 else '2'}</div>
    <div class="pt-info">
      <div class="pt-label {c2}">Tailor</div>
      <div class="pt-sub {c2}">AI resume</div>
    </div>
  </div>
  <div class="pt-connector {conn2}"></div>
  <div class="pt-step">
    <div class="pt-circle {c3}">{'✓' if step>=5 else '3'}</div>
    <div class="pt-info">
      <div class="pt-label {c3}">Send</div>
      <div class="pt-sub {c3}">Apply</div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Resume Input ──────────────────────────────────────────────
with st.expander("📄 Master Resume — click to edit", expanded=(step == 0)):
    master_resume = st.text_area(
        "Your full resume",
        height=260,
        placeholder="Paste your full resume here...",
        label_visibility="collapsed",
        value="""HARIKRISHNAN S
AI/ML Engineer | Kerala, India | harikrishnan@gmail.com
GitHub: harikrishnan200228 | LinkedIn: linkedin.com/in/harikrishnan

PROFESSIONAL SUMMARY
AI/ML Engineer with 1+ year of experience building production-grade LLM applications,
RAG pipelines, and agentic AI systems. Specialized in LangChain, Groq API, FastAPI,
and Streamlit. Proven track record delivering clinical AI tools and intelligent chatbots.

EXPERIENCE
AI/ML Engineer — Tranetech Software Solutions (UL Cyberpark, Calicut)
• Built multi-tool agentic clinical discharge summary system using LangChain + Groq/Llama
• Developed RAG-powered portfolio chatbot (Portfolio GPT) with ChromaDB + HuggingFace embeddings
• Deployed ML models via FastAPI with real-time inference endpoints
• Created Power BI dashboards for operational analytics

PROJECTS
• Agentic Clinical Discharge Summary System — LangChain, Groq, PDF OCR, multi-tool agents
• Portfolio GPT — RAG chatbot, LangChain, ChromaDB, Streamlit, HuggingFace Spaces
• Breast Cancer Risk Prediction — Ensemble/Deep Learning, 92% accuracy

SKILLS
Python, LangChain, LangGraph, LangGraph Studio, Groq API, FastAPI, Streamlit,
ChromaDB, HuggingFace, Playwright, Docker, Git, Power BI

EDUCATION
B.Tech Computer Science — APJ Abdul Kalam Technological University, 2023""",
    )

# ══════════════════════════════════════════════════════════════
# STEP 1 — SCOUT AGENT
# ══════════════════════════════════════════════════════════════
st.markdown("""
<div class="section-hdr">
  <div class="section-hdr-text">Step 1 — Scout Agent</div>
  <div class="section-hdr-line"></div>
</div>
""", unsafe_allow_html=True)

col_agent1, col_btn1 = st.columns([4, 1])

with col_agent1:
    badge1 = "badge-done" if step >= 1 else "badge-ready"
    badge_txt1 = "✓ Complete" if step >= 1 else "Ready"
    card_cls1 = "done" if step >= 1 else "active"
    st.markdown(f"""
    <div class="agent-action {card_cls1}">
      <div class="aa-icon">🔍</div>
      <div class="aa-body">
        <div class="aa-title">Agent 1 — Scout</div>
        <div class="aa-desc">Searches for <strong>{job_role}</strong> openings in <strong>{location}</strong> and scores each match against your resume</div>
      </div>
      <div class="aa-badge {badge1}">{badge_txt1}</div>
    </div>
    """, unsafe_allow_html=True)

with col_btn1:
    st.write("")
    if step == 0:
        if st.button("🔍 Run Scout", type="primary", use_container_width=True):
            with st.spinner("Scouting jobs..."):
                from core.state import AgentState
                init_s: AgentState = {
                    "job_role": job_role, "location": location,
                    "master_resume": master_resume,
                    "candidate_name": candidate_name, "candidate_email": candidate_email,
                    "job_listings": [], "tailored_resume": "", "cover_letter": "",
                    "email_status": "", "email_draft": "",
                    "selected_job": None, "current_step": "start", "errors": [],
                }
                result = scout_agent(init_s)
                st.session_state.job_listings = result["job_listings"]
                st.session_state.agent_state  = result
                st.session_state.step = 1
                time.sleep(0.4)
            st.rerun()

# ══════════════════════════════════════════════════════════════
# STEP 2 — JOB SELECTION
# ══════════════════════════════════════════════════════════════
if step >= 1:
    st.markdown("""
    <div class="section-hdr">
      <div class="section-hdr-text">Step 2 — Select a Job</div>
      <div class="section-hdr-line"></div>
    </div>
    """, unsafe_allow_html=True)

    jobs = st.session_state.job_listings

    for i, job in enumerate(jobs):
        score = job.get("match_score", 0)
        score_cls = "score-high" if score >= 75 else "score-mid" if score >= 55 else "score-low"
        selected = st.session_state.selected_job == job
        card_cls = "job-card selected" if selected else "job-card"

        col_card, col_sel = st.columns([5, 1])
        with col_card:
            st.markdown(f"""
            <div class="{card_cls}">
              <div class="jc-top">
                <div>
                  <div class="jc-title">{job['title']}</div>
                  <div class="jc-company">🏢 {job['company']} &nbsp;·&nbsp; 📍 {job['location']}</div>
                </div>
                <span class="score-pill {score_cls}">⚡ {score}%</span>
              </div>
              <div class="jc-desc">{job['description'][:180]}...</div>
            </div>
            """, unsafe_allow_html=True)
        with col_sel:
            btn_label = "✓ Selected" if selected else "Select"
            if st.button(btn_label, key=f"sel_{i}", use_container_width=True,
                         type="primary" if selected else "secondary"):
                st.session_state.selected_job = job
                if step < 2:
                    st.session_state.step = 2
                st.rerun()

# ══════════════════════════════════════════════════════════════
# STEP 3 — TAILOR AGENT
# ══════════════════════════════════════════════════════════════
if step >= 2 and st.session_state.selected_job:
    st.markdown("""
    <div class="section-hdr">
      <div class="section-hdr-text">Step 3 — Tailor Agent</div>
      <div class="section-hdr-line"></div>
    </div>
    """, unsafe_allow_html=True)

    sel_job = st.session_state.selected_job
    col_agent2, col_btn2 = st.columns([4, 1])

    with col_agent2:
        badge2   = "badge-done" if step >= 3 else "badge-ready"
        badge_t2 = "✓ Complete" if step >= 3 else "Ready"
        card2    = "done" if step >= 3 else "active"
        st.markdown(f"""
        <div class="agent-action {card2}">
          <div class="aa-icon">✍</div>
          <div class="aa-body">
            <div class="aa-title">Agent 2 — Tailor</div>
            <div class="aa-desc">Groq LLaMA3-70B rewrites your resume and writes a cover letter for <strong>{sel_job['title']}</strong> at <strong>{sel_job['company']}</strong></div>
          </div>
          <div class="aa-badge {badge2}">{badge_t2}</div>
        </div>
        """, unsafe_allow_html=True)

    with col_btn2:
        st.write("")
        if step == 2:
            if st.button("✍ Run Tailor", type="primary", use_container_width=True):
                if not os.getenv("GROQ_API_KEY"):
                    st.error("Add your Groq API key in the sidebar first!")
                else:
                    with st.spinner("LLaMA3-70B tailoring your resume..."):
                        state = st.session_state.agent_state
                        state["selected_job"]    = sel_job
                        state["master_resume"]   = master_resume
                        state["candidate_name"]  = candidate_name
                        state["candidate_email"] = candidate_email
                        result = tailor_agent(state)
                        st.session_state.agent_state = result
                        st.session_state.step = 3
                    st.rerun()

if step >= 3:
    state = st.session_state.agent_state
    tab_resume, tab_cover = st.tabs(["📄 Tailored Resume", "✉ Cover Letter"])
    with tab_resume:
        st.markdown('<div class="result-box">' + state.get("tailored_resume","").replace("\n","<br>") + "</div>", unsafe_allow_html=True)
        st.download_button("⬇ Download Tailored Resume", state.get("tailored_resume",""), "tailored_resume.txt", use_container_width=True)
    with tab_cover:
        st.markdown('<div class="result-box">' + state.get("cover_letter","").replace("\n","<br>") + "</div>", unsafe_allow_html=True)
        st.download_button("⬇ Download Cover Letter", state.get("cover_letter",""), "cover_letter.txt", use_container_width=True)

# ══════════════════════════════════════════════════════════════
# STEP 4 — SENDER AGENT
# ══════════════════════════════════════════════════════════════
if step >= 3:
    st.markdown("""
    <div class="section-hdr">
      <div class="section-hdr-text">Step 4 — Sender Agent</div>
      <div class="section-hdr-line"></div>
    </div>
    """, unsafe_allow_html=True)

    col_agent3, col_btn3 = st.columns([4, 1])

    with col_agent3:
        badge3   = "badge-done" if step >= 5 else "badge-ready"
        badge_t3 = "✓ Sent!" if step >= 5 else "Ready"
        card3    = "done" if step >= 5 else "active"
        st.markdown(f"""
        <div class="agent-action {card3}">
          <div class="aa-icon">📧</div>
          <div class="aa-body">
            <div class="aa-title">Agent 3 — Sender</div>
            <div class="aa-desc">Composes a professional application email and sends it via Gmail SMTP to the hiring team</div>
          </div>
          <div class="aa-badge {badge3}">{badge_t3}</div>
        </div>
        """, unsafe_allow_html=True)

    with col_btn3:
        st.write("")
        if step == 3:
            if st.button("📧 Draft Email", type="primary", use_container_width=True):
                state = st.session_state.agent_state
                state["candidate_name"]  = candidate_name
                state["candidate_email"] = candidate_email
                result = sender_agent(state, send=False)
                st.session_state.agent_state = result
                st.session_state.step = 4
                st.rerun()

if step >= 4:
    state = st.session_state.agent_state

    # Email preview with fake mail-client chrome
    st.markdown("""
    <div class="email-preview">
      <div class="email-preview-header">
        <div class="email-dot" style="background:#ff5f57"></div>
        <div class="email-dot" style="background:#febc2e"></div>
        <div class="email-dot" style="background:#28c840"></div>
        <span style="margin-left:8px;font-size:12px;color:#334155;font-family:'Inter',sans-serif;">Application Email Preview</span>
      </div>
      <div class="email-preview-body">""" + state.get("email_draft","").replace("\n","<br>") + """</div>
    </div>
    """, unsafe_allow_html=True)

    col_send, col_skip = st.columns(2)
    with col_send:
        if step == 4:
            if st.button("🚀 Send Application Email", type="primary", use_container_width=True):
                if not os.getenv("GMAIL_APP_PASSWORD"):
                    st.warning("Gmail App Password not set — saved as draft only.")
                    st.session_state.step = 5
                else:
                    with st.spinner("Sending via Gmail..."):
                        state["candidate_name"]  = candidate_name
                        state["candidate_email"] = candidate_email
                        result = sender_agent(state, send=True)
                        st.session_state.agent_state = result
                        st.session_state.step = 5
                st.rerun()
    with col_skip:
        if step == 4:
            if st.button("💾 Save as Draft Only", use_container_width=True):
                st.session_state.step = 5
                st.rerun()

# ══════════════════════════════════════════════════════════════
# DONE
# ══════════════════════════════════════════════════════════════
if step >= 5:
    job   = st.session_state.selected_job
    state = st.session_state.agent_state
    email_status = state.get("email_status", "drafted") if state else "drafted"
    is_sent = email_status == "sent"

    status_msg = "Application Sent!" if is_sent else "Draft Ready — Send Manually"

    st.markdown(f"""
    <div class="success-card">
      <div style="font-size:48px;margin-bottom:12px;">{'🚀' if is_sent else '✅'}</div>
      <h2>{status_msg}</h2>
      <p>{'Your application was delivered to the hiring team.' if is_sent else 'Your tailored resume and cover letter are ready.'}</p>
      <div>
        <div class="success-stat">
          <div class="success-stat-val">{job['title'] if job else 'Role'}</div>
          <div class="success-stat-lbl">Position Applied</div>
        </div>
        <div class="success-stat">
          <div class="success-stat-val">{job['company'] if job else '—'}</div>
          <div class="success-stat-lbl">Company</div>
        </div>
        <div class="success-stat">
          <div class="success-stat-val">{'Sent ✓' if is_sent else 'Drafted'}</div>
          <div class="success-stat-lbl">Email Status</div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("🔄 Apply to Another Job", type="primary", use_container_width=True):
            st.session_state.step = 2
            st.session_state.selected_job = None
            st.rerun()
    with col_b:
        if st.button("🆕 Start Fresh", use_container_width=True):
            for k in ["step","job_listings","selected_job","agent_state","errors"]:
                st.session_state[k] = (0 if k=="step" else ([] if k in ["job_listings","errors"] else None))
            st.rerun()
