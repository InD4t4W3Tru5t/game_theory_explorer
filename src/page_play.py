"""
page_play.py
============
Interactive single-round or multi-round game against a chosen AI strategy.
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from src.strategies import STRATEGIES, STRATEGY_DESC, STRATEGY_COLORS, PAYOFF, PAYOFF_LABELS, run_match


def render():
    st.markdown("""
    <div class="hero">
        <h1>🎲 Play the Prisoner's Dilemma</h1>
        <p>Choose your strategy and face off against an AI opponent.</p>
    </div>
    """, unsafe_allow_html=True)

    col_ctrl, col_result = st.columns([1, 1.4], gap="large")

    with col_ctrl:
        st.subheader("⚙️ Game Settings")
        opponent_name = st.selectbox("Choose your opponent", list(STRATEGIES.keys()), index=2)
        rounds = st.slider("Number of rounds", 1, 200, 50)
        your_strategy = st.selectbox("Your strategy", list(STRATEGIES.keys()), index=2)
        st.caption(f"*{STRATEGY_DESC[your_strategy]}*")
        st.caption(f"**Opponent:** {STRATEGY_DESC[opponent_name]}")

        play_btn = st.button("▶️ Run Simulation", use_container_width=True, type="primary")

    if play_btn or "play_results" in st.session_state:
        if play_btn:
            your_fn  = STRATEGIES[your_strategy]
            opp_fn   = STRATEGIES[opponent_name]
            scores_y, scores_o, hist_y, hist_o = run_match(your_fn, opp_fn, rounds)
            st.session_state["play_results"] = (scores_y, scores_o, hist_y, hist_o,
                                                 your_strategy, opponent_name, rounds)

        scores_y, scores_o, hist_y, hist_o, ys, on, rds = st.session_state["play_results"]

        total_y = sum(scores_y)
        total_o = sum(scores_o)
        coop_y  = hist_y.count("C") / len(hist_y) * 100
        coop_o  = hist_o.count("C") / len(hist_o) * 100

        with col_result:
            st.subheader("📊 Match Results")
            m1, m2, m3 = st.columns(3)
            m1.metric("Your Total Score",     total_y, f"Avg {total_y/rds:.1f}/round")
            m2.metric("Opponent Total Score", total_o, f"Avg {total_o/rds:.1f}/round")
            winner = ys if total_y > total_o else (on if total_o > total_y else "Tie 🤝")
            m3.metric("Winner", winner)

        # ── Cumulative score chart ────────────────────────────────────────────
        cum_y = pd.Series(scores_y).cumsum().tolist()
        cum_o = pd.Series(scores_o).cumsum().tolist()

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=list(range(1, rds + 1)), y=cum_y,
            name=f"You ({ys})", mode="lines",
            line=dict(color=STRATEGY_COLORS.get(ys, "#3498db"), width=3),
            fill="tozeroy", fillcolor=f"rgba(52,152,219,0.1)",
        ))
        fig.add_trace(go.Scatter(
            x=list(range(1, rds + 1)), y=cum_o,
            name=f"Opponent ({on})", mode="lines",
            line=dict(color=STRATEGY_COLORS.get(on, "#e74c3c"), width=3),
        ))
        fig.update_layout(
            title="Cumulative Score Over Rounds",
            xaxis_title="Round", yaxis_title="Cumulative Score",
            legend=dict(orientation="h", y=1.12, x=0.5, xanchor="center"),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(15,20,30,0.6)",
            font=dict(color="#e0e0e0"), height=340,
        )
        st.plotly_chart(fig, use_container_width=True)

        # ── Move history heatmap ──────────────────────────────────────────────
        st.subheader("🕹️ Move-by-Move History")
        move_map = {"C": 1, "D": 0}
        z = [[move_map[m] for m in hist_y],
             [move_map[m] for m in hist_o]]
        fig2 = go.Figure(data=go.Heatmap(
            z=z,
            colorscale=[[0, "#e74c3c"], [1, "#2ecc71"]],
            showscale=False,
            xgap=2,
        ))
        fig2.update_layout(
            yaxis=dict(tickvals=[0, 1], ticktext=[f"You ({ys})", f"Opp ({on})"]),
            xaxis_title="Round",
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(15,20,30,0.6)",
            font=dict(color="#e0e0e0"), height=160,
            margin=dict(l=120, r=20, t=10, b=40),
        )
        st.plotly_chart(fig2, use_container_width=True)
        st.caption("🟢 Green = Cooperate  🔴 Red = Defect")

        # ── Cooperation rates ─────────────────────────────────────────────────
        col_a, col_b = st.columns(2)
        col_a.metric("Your Cooperation Rate",      f"{coop_y:.0f}%")
        col_b.metric("Opponent Cooperation Rate",  f"{coop_o:.0f}%")
