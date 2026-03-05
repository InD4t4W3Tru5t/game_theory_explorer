"""
page_evolution.py
=================
Evolutionary dynamics: population shares evolve proportionally to fitness
(replicator dynamics). Shows how strategies rise or fall over generations.
"""

import streamlit as st
import plotly.graph_objects as go
import numpy as np
from src.strategies import STRATEGIES, STRATEGY_COLORS, run_match


def _get_avg_score_matrix(rounds=50):
    """Computes average score per round for every pair of strategies (cached)."""
    names = list(STRATEGIES.keys())
    n = len(names)
    avg = np.zeros((n, n))
    for i, na in enumerate(names):
        for j, nb in enumerate(names):
            if i == j:
                # Self-play
                sa, _, *_ = run_match(STRATEGIES[na], STRATEGIES[nb], rounds)
                avg[i][j] = np.mean(sa)
            else:
                sa, sb, *_ = run_match(STRATEGIES[na], STRATEGIES[nb], rounds)
                avg[i][j] = np.mean(sa)
    return names, avg


def _replicator_step(pop, avg_matrix):
    """One step of discrete replicator dynamics."""
    n = len(pop)
    fitness = avg_matrix @ pop          # expected payoff vs current population
    mean_f  = pop @ fitness             # population mean fitness
    if mean_f == 0:
        return pop
    new_pop = pop * fitness / mean_f
    return new_pop / new_pop.sum()      # renormalise


def render():
    st.markdown("""
    <div class="hero">
        <h1>📈 Strategy Evolution</h1>
        <p>Watch how populations of strategies evolve under selection pressure.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    **Replicator Dynamics** models how populations evolve: strategies that score
    above average grow in share; those below average shrink.
    Start with equal shares, set generations, and watch the ecosystem evolve.
    """)

    col_ctrl, _ = st.columns([1, 2])
    with col_ctrl:
        generations = st.slider("Generations", 20, 500, 100)
        rounds_pm   = st.slider("Rounds per match (fitness calc)", 10, 100, 30)
        run_btn = st.button("🧬 Evolve!", use_container_width=True, type="primary")

    if run_btn or "evo_history" in st.session_state:
        if run_btn:
            with st.spinner("Computing fitness landscape…"):
                names, avg_matrix = _get_avg_score_matrix(rounds_pm)
            n = len(names)
            pop = np.ones(n) / n   # start equal
            history = [pop.copy()]
            for _ in range(generations):
                pop = _replicator_step(pop, avg_matrix)
                history.append(pop.copy())
            st.session_state["evo_history"] = (history, names)

        history, names = st.session_state["evo_history"]
        hist_arr = np.array(history)   # shape (gens+1, n_strategies)

        # ── Stacked area chart ────────────────────────────────────────────────
        fig = go.Figure()
        for i, name in enumerate(names):
            fig.add_trace(go.Scatter(
                x=list(range(len(history))),
                y=hist_arr[:, i] * 100,
                name=name,
                mode="lines",
                stackgroup="one",
                line=dict(width=0.5, color=STRATEGY_COLORS.get(name, "#888")),
                fillcolor=STRATEGY_COLORS.get(name, "#888"),
            ))
        fig.update_layout(
            title="Population Share Over Generations (%)",
            xaxis_title="Generation",
            yaxis_title="Population Share (%)",
            yaxis=dict(range=[0, 100]),
            legend=dict(orientation="h", y=-0.2, x=0.5, xanchor="center"),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(15,20,30,0.6)",
            font=dict(color="#e0e0e0"), height=450,
        )
        st.plotly_chart(fig, use_container_width=True)

        # ── Final population table ────────────────────────────────────────────
        st.subheader("🏁 Final Population Share")
        final = hist_arr[-1]
        col_a, col_b = st.columns(2)
        sorted_idx = np.argsort(final)[::-1]
        for rank, idx in enumerate(sorted_idx):
            (col_a if rank % 2 == 0 else col_b).metric(
                names[idx], f"{final[idx]*100:.1f}%",
                delta=f"{'↑' if final[idx] > 1/len(names) else '↓'} vs start"
            )
