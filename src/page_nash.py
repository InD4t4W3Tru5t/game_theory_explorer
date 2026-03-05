"""
page_nash.py
============
Interactive Nash Equilibrium explorer for general 2×2 games.
Users can slide payoff values and see how equilibria shift.
"""

import streamlit as st
import plotly.graph_objects as go
import numpy as np


def _find_nash(T, R, P, S):
    """
    For symmetric 2×2 game with payoff ordering defined by T, R, P, S.
    Returns list of pure Nash Equilibria and mixed-strategy probability.
    Payoff matrix (row player):
        Cooperate vs Cooperate = R
        Cooperate vs Defect    = S
        Defect vs Cooperate    = T
        Defect vs Defect       = P
    """
    nash = []
    # (C,C): no deviation? C→D gives T vs R for deviator; stays if R>=T
    if R >= T and R >= S:
        nash.append(("Cooperate", "Cooperate"))
    # (D,D): no deviation? D→C gives S vs P for deviator; stays if P>=S
    if P >= S and P >= T:  # deviating to C gives S; stays if P>=S
        nash.append(("Defect", "Defect"))

    # Mixed strategy: p such that T*p + P*(1-p) = R*p + S*(1-p)  (indifference)
    # (T-P-R+S)*p = S-P  => p = (S-P)/(T-P-R+S)
    denom = (T - P - R + S)
    p_mix = None
    if abs(denom) > 1e-9:
        p = (S - P) / denom
        if 0 < p < 1:
            p_mix = p

    return nash, p_mix


def render():
    st.markdown("""
    <div class="hero">
        <h1>🧠 Nash Equilibrium Explorer</h1>
        <p>Adjust payoffs and discover how Nash Equilibria emerge and shift.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    A **Nash Equilibrium** is a strategy profile where no player benefits from
    unilaterally switching. Adjust the four payoff parameters and see how the
    equilibria change in real-time.
    """)

    col_sliders, col_viz = st.columns([1, 1.3], gap="large")

    with col_sliders:
        st.subheader("🎚️ Payoff Parameters")
        T = st.slider("T – Temptation (defect vs cooperator)", 0.0, 10.0, 5.0, 0.1)
        R = st.slider("R – Reward (both cooperate)",          0.0, 10.0, 3.0, 0.1)
        P = st.slider("P – Punishment (both defect)",         0.0, 10.0, 1.0, 0.1)
        S = st.slider("S – Sucker (cooperate vs defector)",   0.0, 10.0, 0.0, 0.1)

        st.markdown("---")
        st.markdown(f"""
**Current ordering:** T={T} R={R} P={P} S={S}

{"✅ Valid Prisoner's Dilemma" if T > R > P > S else
 "⚠️ Not a classic PD — exploring other game types!"}
        """)

        nash_eq, p_mix = _find_nash(T, R, P, S)
        st.subheader("🏁 Nash Equilibria Found")
        if not nash_eq and p_mix is None:
            st.error("No pure or mixed Nash Equilibrium detected.")
        for eq in nash_eq:
            st.success(f"Pure NE: ({eq[0]}, {eq[1]})")
        if p_mix is not None:
            st.info(f"Mixed NE: cooperate with probability **p = {p_mix:.3f}**")

    with col_viz:
        st.subheader("📊 Payoff Matrix Visualisation")
        _draw_matrix(T, R, P, S, nash_eq)

        st.subheader("📉 Best-Response Analysis")
        _best_response_plot(T, R, P, S, p_mix)


def _draw_matrix(T, R, P, S, nash_eq):
    z = [[R, S], [T, P]]
    annotations = [
        [f"R = {R:.1f}<br>(C,C)", f"S = {S:.1f}<br>(C,D)"],
        [f"T = {T:.1f}<br>(D,C)", f"P = {P:.1f}<br>(D,D)"],
    ]
    nash_cells = set()
    if ("Cooperate", "Cooperate") in nash_eq: nash_cells.add((0, 0))
    if ("Defect", "Defect")       in nash_eq: nash_cells.add((1, 1))

    fig = go.Figure(data=go.Heatmap(
        z=z,
        colorscale=[[0, "#8b1a1a"], [0.5, "#5a4a00"], [1.0, "#1a6e3c"]],
        showscale=True,
        xgap=6, ygap=6,
        zmin=0, zmax=10,
    ))
    for i in range(2):
        for j in range(2):
            border = " ★NE" if (i, j) in nash_cells else ""
            fig.add_annotation(
                x=j, y=i,
                text=annotations[i][j] + border,
                showarrow=False,
                font=dict(color="white", size=13),
            )
    fig.update_layout(
        xaxis=dict(tickvals=[0,1], ticktext=["Cooperate","Defect"], title="Opponent"),
        yaxis=dict(tickvals=[0,1], ticktext=["Cooperate","Defect"], title="You"),
        height=300, paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#e0e0e0"),
        margin=dict(l=10,r=10,t=10,b=10),
    )
    st.plotly_chart(fig, use_container_width=True)


def _best_response_plot(T, R, P, S, p_mix):
    """
    Shows expected payoff of each action as a function of
    opponent's cooperation probability q.
    """
    q = np.linspace(0, 1, 200)
    payoff_C = R * q + S * (1 - q)   # cooperate
    payoff_D = T * q + P * (1 - q)   # defect

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=q, y=payoff_C, name="Cooperate 🤝",
                             line=dict(color="#2ecc71", width=2.5)))
    fig.add_trace(go.Scatter(x=q, y=payoff_D, name="Defect 🗡️",
                             line=dict(color="#e74c3c", width=2.5)))
    if p_mix is not None:
        fig.add_vline(x=p_mix, line_dash="dash", line_color="#f1c40f",
                      annotation_text=f"Mixed NE q={p_mix:.2f}",
                      annotation_position="top right")
    fig.update_layout(
        xaxis_title="Opponent Cooperation Probability (q)",
        yaxis_title="Expected Payoff",
        legend=dict(orientation="h", y=1.12, x=0.5, xanchor="center"),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(15,20,30,0.6)",
        font=dict(color="#e0e0e0"), height=300,
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption("The crossing point (if any) is where both actions yield equal payoff — the mixed Nash Equilibrium.")
