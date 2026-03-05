"""
page_intro.py
=============
Landing page: conceptual explanation + interactive animated payoff matrix.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.io as pio
import numpy as np


def render():
    # ── Hero banner ──────────────────────────────────────────────────────────
    st.markdown("""
    <div class="hero">
        <h1>🎮 Game Theory & Prisoner's Dilemma</h1>
        <p>Explore one of the most famous thought experiments in mathematics,
        economics, and evolutionary biology.</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Two-column layout: concept + matrix ──────────────────────────────────
    col_text, col_matrix = st.columns([1, 1], gap="large")

    with col_text:
        st.subheader("📖 What is the Prisoner's Dilemma?")
        st.markdown("""
Two suspects are arrested. They cannot communicate.
Each must choose: **Cooperate** 🤝 (stay silent) or **Defect** 🗡️ (betray).

The dilemma arises because the **dominant strategy** for each individual
(defect) leads to a **worse collective outcome** than if both cooperated.

| Outcome | Description |
|---------|-------------|
| **T** – Temptation | Defect while opponent cooperates → **best personal gain** |
| **R** – Reward | Both cooperate → **good mutual outcome** |
| **P** – Punishment | Both defect → **Nash Equilibrium** (stable but poor) |
| **S** – Sucker | Cooperate while opponent defects → **worst outcome** |

The payoff ordering must satisfy: **T > R > P > S**

This app uses the classic values: **T=5, R=3, P=1, S=0**
        """)

        st.info("💡 **Key insight:** Individual rationality leads to collective irrationality. "
                "This explains arms races, climate inaction, price wars, and more.")

        st.subheader("🌍 Real-World Examples")
        examples = {
            "☢️ Nuclear Arms Race": "USA vs USSR — both built weapons neither wanted used.",
            "🌡️ Climate Change":    "Nations benefit from others reducing emissions without reducing own.",
            "💰 Price Wars":        "Airlines slash prices hurting all carriers' profits.",
            "🐟 Overfishing":       "Each boat maximises catch, depleting shared fish stocks.",
            "💊 Doping in Sports":  "Athletes dope to gain advantage; all dope and gain nothing.",
        }
        for title, desc in examples.items():
            with st.expander(title):
                st.write(desc)

    with col_matrix:
        st.subheader("🗂️ Interactive Payoff Matrix")
        _payoff_heatmap()

    st.markdown("---")
    st.subheader("📐 The Mathematics Behind It")
    col1, col2, col3 = st.columns(3)
    col1.metric("Temptation (T)", "5", "Best individual outcome")
    col2.metric("Reward (R)",     "3", "Best collective outcome")
    col3.metric("Punishment (P)", "1", "Nash Equilibrium")
    st.metric("Sucker's Payoff (S)", "0", "Worst individual outcome")

    st.markdown("""
    **Why is (Defect, Defect) the Nash Equilibrium?**
    > A Nash Equilibrium is a state where no player can improve their outcome
    > by *unilaterally* changing strategy. If your opponent defects, defecting
    > gives you 1 vs 0 — always better. If your opponent cooperates, defecting
    > gives you 5 vs 3 — still better. **Defect is a dominant strategy.**
    """)


def _payoff_heatmap():
    """Renders an annotated heatmap of the 2×2 payoff matrix."""
    # z encodes "goodness" for colour; annotations show actual payoffs
    z = [[2, 0],   # row = Cooperate: (R,R)=good  (S,T)=bad-for-row
         [3, 1]]   # row = Defect:    (T,S)=great  (P,P)=mid

    annotations = [
        ["You: 3  |  Opp: 3<br><b>Reward (R,R)</b>",
         "You: 0  |  Opp: 5<br><b>Sucker (S,T)</b>"],
        ["You: 5  |  Opp: 0<br><b>Temptation (T,S)</b>",
         "You: 1  |  Opp: 1<br><b>Punishment (P,P) ★Nash</b>"],
    ]

    fig = go.Figure(data=go.Heatmap(
        z=z,
        colorscale=[[0, "#8b1a1a"], [0.33, "#5a4a00"],
                    [0.66, "#1a6e3c"], [1.0, "#00a86b"]],
        showscale=False,
        xgap=6, ygap=6,
    ))

    for i in range(2):
        for j in range(2):
            fig.add_annotation(
                x=j, y=i,
                text=annotations[i][j],
                showarrow=False,
                font=dict(color="white", size=13),
                align="center",
            )

    fig.update_layout(
        xaxis=dict(tickvals=[0, 1], ticktext=["Cooperate 🤝", "Defect 🗡️"],
                   title="Opponent's Choice", tickfont=dict(size=13)),
        yaxis=dict(tickvals=[0, 1], ticktext=["Cooperate 🤝", "Defect 🗡️"],
                   title="Your Choice", tickfont=dict(size=13)),
        margin=dict(l=20, r=20, t=20, b=20),
        height=320,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e0e0e0"),
    )
    st.plotly_chart(fig, use_container_width=True)
