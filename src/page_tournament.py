"""
page_tournament.py
==================
Round-robin tournament: every strategy plays every other strategy.
Renders a results heatmap and ranking bar chart.
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from src.strategies import STRATEGIES, STRATEGY_COLORS, run_match


def render():
    st.markdown("""
    <div class="hero">
        <h1>🔁 Iterated Tournament</h1>
        <p>Every strategy faces every other in a round-robin. Who dominates?</p>
    </div>
    """, unsafe_allow_html=True)

    col_ctrl, _ = st.columns([1, 2])
    with col_ctrl:
        rounds = st.slider("Rounds per match", 10, 300, 100)
        run_btn = st.button("🏆 Run Tournament", use_container_width=True, type="primary")

    if run_btn or "tournament_df" in st.session_state:
        if run_btn:
            names = list(STRATEGIES.keys())
            score_matrix = {n: {m: 0 for m in names} for n in names}

            with st.spinner("Simulating all match-ups…"):
                for i, na in enumerate(names):
                    for j, nb in enumerate(names):
                        if i == j:
                            continue
                        sa, sb, *_ = run_match(STRATEGIES[na], STRATEGIES[nb], rounds)
                        score_matrix[na][nb] = sum(sa)
                        score_matrix[nb][na] = sum(sb)

            df = pd.DataFrame(score_matrix).T  # rows=player, cols=opponent
            df["Total"] = df.sum(axis=1)
            df = df.sort_values("Total", ascending=False)
            st.session_state["tournament_df"] = df

        df = st.session_state["tournament_df"]
        names = list(df.index)

        # ── Ranking ───────────────────────────────────────────────────────────
        st.subheader("🏅 Tournament Ranking")
        colors = [STRATEGY_COLORS.get(n, "#888") for n in names]
        fig_bar = go.Figure(go.Bar(
            x=df["Total"].values,
            y=names,
            orientation="h",
            marker_color=colors,
            text=df["Total"].values,
            textposition="outside",
        ))
        fig_bar.update_layout(
            xaxis_title="Total Score",
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(15,20,30,0.6)",
            font=dict(color="#e0e0e0"), height=380,
            margin=dict(l=150, r=60, t=20, b=40),
            yaxis=dict(autorange="reversed"),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

        # ── Head-to-head heatmap ──────────────────────────────────────────────
        st.subheader("🗺️ Head-to-Head Score Matrix")
        h2h = df[names].values.astype(float)
        # Self-play: set diagonal to NaN for display
        np.fill_diagonal(h2h, np.nan)

        fig_heat = go.Figure(data=go.Heatmap(
            z=h2h,
            x=names, y=names,
            colorscale="RdYlGn",
            text=[[f"{v:.0f}" if not np.isnan(v) else "—"
                   for v in row] for row in h2h],
            texttemplate="%{text}",
            textfont=dict(size=11),
            showscale=True,
            xgap=3, ygap=3,
        ))
        fig_heat.update_layout(
            xaxis_title="Opponent",
            yaxis_title="Player",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(15,20,30,0.6)",
            font=dict(color="#e0e0e0"),
            height=480,
            margin=dict(l=140, r=40, t=20, b=120),
        )
        fig_heat.update_xaxes(tickangle=-35)
        st.plotly_chart(fig_heat, use_container_width=True)
        st.caption("Rows = player, Columns = opponent. Higher is better for the row player.")
