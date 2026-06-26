#!/bin/bash
# ── JobAgent AI — Quick Start ─────────────────────────────────
echo ""
echo "🤖 JobAgent AI — Multi-Agent Job Application System"
echo "════════════════════════════════════════════════════"
echo ""

if [ ! -f .env ]; then
    echo "⚠️  No .env found. Copying from .env.example..."
    cp .env.example .env
    echo "   → Edit .env and add your GROQ_API_KEY"
    echo ""
fi

MODE=${1:-"ui"}

if [ "$MODE" = "full" ]; then
    echo "1️⃣  Starting FastAPI backend (port 8000)..."
    python api.py &
    API_PID=$!
    sleep 2
    echo "   → API: http://localhost:8000"
    echo "   → Swagger: http://localhost:8000/docs"
    echo ""
fi

echo "2️⃣  Starting Streamlit UI..."
echo "   → Open http://localhost:8501"
echo ""
streamlit run ui/app.py

if [ "$MODE" = "full" ]; then
    kill $API_PID 2>/dev/null
fi
