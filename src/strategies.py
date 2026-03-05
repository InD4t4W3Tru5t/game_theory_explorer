"""
strategies.py
=============
Defines all Prisoner's Dilemma strategies used across pages.
Each strategy is a callable: (my_history, opp_history) -> "C" | "D"
"""

import random


# ── Core payoff matrix ───────────────────────────────────────────────────────
# Returns (my_score, opponent_score)
PAYOFF = {
    ("C", "C"): (3, 3),   # mutual cooperation  — Reward
    ("C", "D"): (0, 5),   # sucker's payoff    — Sucker / Temptation
    ("D", "C"): (5, 0),   # temptation          — Temptation / Sucker
    ("D", "D"): (1, 1),   # mutual defection    — Punishment (Nash eq.)
}

PAYOFF_LABELS = {
    ("C", "C"): "Reward (R)",
    ("C", "D"): "Sucker (S)",
    ("D", "C"): "Temptation (T)",
    ("D", "D"): "Punishment (P)",
}


# ── Strategy implementations ─────────────────────────────────────────────────

def always_cooperate(my_hist, opp_hist):
    """Always cooperates — the naive altruist."""
    return "C"

def always_defect(my_hist, opp_hist):
    """Always defects — pure self-interest."""
    return "D"

def tit_for_tat(my_hist, opp_hist):
    """Copies opponent's last move; starts with cooperation."""
    if not opp_hist:
        return "C"
    return opp_hist[-1]

def tit_for_two_tats(my_hist, opp_hist):
    """Defects only if opponent defected TWICE in a row."""
    if len(opp_hist) < 2:
        return "C"
    return "D" if opp_hist[-1] == "D" and opp_hist[-2] == "D" else "C"

def grudger(my_hist, opp_hist):
    """Cooperates until betrayed once, then defects forever."""
    if "D" in opp_hist:
        return "D"
    return "C"

def random_strategy(my_hist, opp_hist):
    """Chooses randomly with equal probability."""
    return random.choice(["C", "D"])

def pavlov(my_hist, opp_hist):
    """Win-Stay Lose-Shift: repeats last move if it paid off, else switches."""
    if not my_hist:
        return "C"
    last_score = PAYOFF[(my_hist[-1], opp_hist[-1])][0]
    # "Win" = score >= 3
    return my_hist[-1] if last_score >= 3 else ("D" if my_hist[-1] == "C" else "C")


# ── Registry ─────────────────────────────────────────────────────────────────
STRATEGIES = {
    "Always Cooperate":   always_cooperate,
    "Always Defect":      always_defect,
    "Tit for Tat":        tit_for_tat,
    "Tit for 2 Tats":     tit_for_two_tats,
    "Grudger":            grudger,
    "Random":             random_strategy,
    "Pavlov":             pavlov,
}

STRATEGY_COLORS = {
    "Always Cooperate":  "#2ecc71",
    "Always Defect":     "#e74c3c",
    "Tit for Tat":       "#3498db",
    "Tit for 2 Tats":    "#9b59b6",
    "Grudger":           "#e67e22",
    "Random":            "#95a5a6",
    "Pavlov":            "#1abc9c",
}

STRATEGY_DESC = {
    "Always Cooperate":  "Never defects. Maximises social welfare but is easily exploited.",
    "Always Defect":     "Never cooperates. Rational in a single round but destroys trust.",
    "Tit for Tat":       "Mirrors opponent. Rewards cooperation, punishes defection once.",
    "Tit for 2 Tats":    "Forgives one betrayal. More lenient than TfT, harder to provoke.",
    "Grudger":           "One strike and you're out. Long memory, never forgives.",
    "Random":            "Coin flip every round. Unpredictable but ultimately mediocre.",
    "Pavlov":            "Win-Stay Lose-Shift. Exploits cooperators, recovers from mistakes.",
}


# ── Helper: run a single match ────────────────────────────────────────────────
def run_match(strat_a, strat_b, rounds=50):
    """
    Runs `rounds` of PD between two strategy functions.
    Returns (scores_a, scores_b, history_a, history_b).
    """
    hist_a, hist_b = [], []
    scores_a, scores_b = [], []

    for _ in range(rounds):
        move_a = strat_a(hist_a[:], hist_b[:])
        move_b = strat_b(hist_b[:], hist_a[:])
        sa, sb = PAYOFF[(move_a, move_b)]
        hist_a.append(move_a); hist_b.append(move_b)
        scores_a.append(sa);   scores_b.append(sb)

    return scores_a, scores_b, hist_a, hist_b
