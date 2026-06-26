---
title: JobAgent AI
emoji: 🤖
colorFrom: indigo
colorTo: blue
sdk: streamlit
sdk_version: "1.40.0"
app_file: ui/app.py
pinned: false
license: mit
short_description: Multi-agent AI that scouts jobs, tailors your resume, and sends applications
---

# 🤖 JobAgent AI — Multi-Agent Job Application System

> **Scout Agent → Tailor Agent → Sender Agent**  
> Built with LangGraph · Groq LLaMA3-70B · Playwright · FastAPI · Streamlit

---

## 🚀 Live Demo

This Space runs the full 3-agent pipeline:

| Agent | What it does |
|-------|-------------|
| 🔍 **Scout** | Finds matching job listings (live scrape + mock fallback) |
| ✍ **Tailor** | Rewrites your resume + writes cover letter using LLaMA3-70B |
| 📧 **Sender** | Composes and sends (or drafts) your application email |

## ⚙️ Setup

1. Add your **Groq API key** in the sidebar (free at [console.groq.com](https://console.groq.com))
2. Paste your resume
3. Click **Run Scout → Select Job → Run Tailor → Send**

For real email sending, add Gmail credentials in the sidebar.

---

## 🏗️ Architecture

```
Scout Agent (Playwright/mock)
    ↓
Tailor Agent (LangGraph + Groq LLaMA3-70B)
    ↓
Sender Agent (Gmail SMTP)
    ↓
Streamlit UI Dashboard
```

## 📦 Tech Stack

- **LangGraph** — multi-agent orchestration with conditional routing
- **LangChain + Groq** — LLM calls (LLaMA3-70B-8192, free tier)
- **Playwright** — headless browser job scraping
- **FastAPI** — REST API backend
- **Streamlit** — interactive demo dashboard

## 🔐 Privacy

- Your resume and API keys are **never stored** — session only
- Email sending uses your own Gmail App Password
- Set `DRY_RUN=true` (default) to preview without sending

---

Built by [Harikrishnan S](https://github.com/harikrishnan200228) · [LinkedIn](https://linkedin.com/in/harikrishnan)
