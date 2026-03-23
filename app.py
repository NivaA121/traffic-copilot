"""
app.py — Traffic Co-Pilot entrypoint (multipage Streamlit app).

Streamlit automatically discovers page files in the pages/ directory:
  - pages/1_🚔_Traffic_Officer.py  → Officer dashboard
  - pages/2_🧭_Safe_Commute.py    → Commuter safe-routing

Run:  streamlit run app.py
"""

import streamlit as st
from config import APP_TITLE, APP_ICON

# ── Page config (only allowed here) ──────────────────────────
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Landing page ──────────────────────────────────────────────
st.markdown(
    """
    <style>
    .landing { text-align: center; padding: 4rem 2rem; }
    .landing h1 { font-size: 2.8rem; margin-bottom: 0.5rem; }
    .landing .sub { color: #5f6368; font-size: 1.15rem; margin-bottom: 2.5rem; }
    .landing-cards { display: flex; gap: 2rem; justify-content: center; flex-wrap: wrap; }
    .landing-card {
        background: #f8f9fa; border-radius: 16px; padding: 2rem 2.5rem;
        width: 320px; text-align: left; border: 1px solid #e0e0e0;
        transition: box-shadow 0.2s, transform 0.2s;
    }
    .landing-card:hover { box-shadow: 0 4px 20px rgba(0,0,0,0.1); transform: translateY(-2px); }
    .landing-card .icon { font-size: 2.5rem; margin-bottom: 0.75rem; }
    .landing-card h3 { margin: 0 0 0.5rem; font-size: 1.2rem; }
    .landing-card p { color: #5f6368; font-size: 0.95rem; margin: 0; }
    </style>

    <div class="landing">
        <h1>🚦 Traffic Co-Pilot</h1>
        <div class="sub">AI-powered incident management &amp; safe routing</div>
        <div class="landing-cards">
            <div class="landing-card">
                <div class="icon">🚔</div>
                <h3>Traffic Officer</h3>
                <p>Report incidents, run AI analysis, get severity scores, dispatch suggestions, and alternate routes.</p>
            </div>
            <div class="landing-card">
                <div class="icon">🧭</div>
                <h3>Safe Commute</h3>
                <p>View live incidents on the map, plan trips, and find safe routes that avoid active crash zones.</p>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.info("👈 Select a page from the sidebar to get started.")
