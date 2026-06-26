"""
Root app.py — Entry point for HuggingFace Spaces.
Spaces looks for app.py at the root level.
This simply imports and runs the Streamlit UI.
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

# Re-export the Streamlit app from ui/app.py
exec(open(os.path.join(os.path.dirname(__file__), "ui", "app.py")).read())
