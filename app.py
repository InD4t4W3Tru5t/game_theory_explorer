"""
Game Theory & Prisoner's Dilemma Explorer
==========================================
Main entry-point for the Streamlit app.
All heavy logic lives in src/; this file only wires the sidebar navigation.
"""

import streamlit as st

st.set_page_config(
    page_title="Game Theory Explorer",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS for visual polish ─────────────────────────────────────────────
st.markdown("""
<style>
    /* Gradient hero banner */
    .hero {
        background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
        border-radius: 16px;
        padding: 2.5rem 2rem;
        margin-bottom: 1.5rem;
        text-align: center;
    }
    .hero h1 { color: #00d4ff; font-size: 2.6rem; margin: 0; }
    .hero p  { color: #cce7ff; font-size: 1.1rem; margin-top: .5rem; }

    /* Payoff cell colours */
    .cell-good  { background:#1a6e3c; color:#fff; border-radius:8px;
                  padding:.6rem 1.2rem; font-size:1.3rem; text-align:center; }
    .cell-bad   { background:#8b1a1a; color:#fff; border-radius:8px;
                  padding:.6rem 1.2rem; font-size:1.3rem; text-align:center; }
    .cell-mid   { background:#5a4a00; color:#fff; border-radius:8px;
                  padding:.6rem 1.2rem; font-size:1.3rem; text-align:center; }
    .cell-nash  { background:#1a3a8b; color:#fff; border-radius:8px;
                  padding:.6rem 1.2rem; font-size:1.3rem; text-align:center; }

    /* Metric cards */
    div[data-testid="metric-container"] {
        background: #1e2130;
        border: 1px solid #2e3250;
        border-radius: 12px;
        padding: .8rem;
    }
    /* Sidebar accent */
    [data-testid="stSidebar"] { background: #0d1117; }
</style>
""", unsafe_allow_html=True)

# ── Sidebar navigation ────────────────────────────────────────────────────────
st.sidebar.markdown("## 🎮 Game Theory Explorer")
st.sidebar.markdown("---")

PAGES = {
    "🏠 Introduction":         "src.page_intro",
    "🎲 Play the Game":        "src.page_play",
    "🔁 Iterated Tournament":  "src.page_tournament",
    "📈 Strategy Evolution":   "src.page_evolution",
    "🧠 Nash Equilibrium":     "src.page_nash",
}

selection = st.sidebar.radio("Navigate", list(PAGES.keys()))
st.sidebar.markdown("---")
st.sidebar.info(
    "Built with ❤️ using Streamlit & Plotly.\n\n"
    "Game Theory concepts: Prisoner's Dilemma, Nash Equilibrium, "
    "Tit-for-Tat, and more."
)

# ── Dynamic page import & render ─────────────────────────────────────────────
import importlib
module = importlib.import_module(PAGES[selection])
module.render()
