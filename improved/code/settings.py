"""Choices the note leaves open. Each is a named switch with its place in the note (see out/choices.tsv)."""
SETTINGS = {
    # Steady-state level of the productivity of automated capital in the shocked sector, relative to the start.
    # Annex 1, printed p. 30: "increase the productivity of automated capital by 300 percent" -> 1 + 300/100.
    "ahat_rule": "one_plus_pct",
    # Initial cost share of automated capital: the remainder of the two printed income-share targets (Annex Table 1.1).
    "theta_m_rule": "remainder",          # "remainder" = frozen form (4 percent). "calibrated" = form chosen after the miss: the share at which
                                          # the 300 percent shock gives the printed -20 percent fall of affected-sector employment (Annex 1,
                                          # printed p. 30), solved by code/run_all.py. A number such as 0.01 or 0.08: diagnostics only.
    # Return on both capitals: the same in both steady states (firm owners' Euler, 1/beta - 1 + delta; not written in the note).
    # Its level does not enter: with the initial cost shares given, the steady-state change needs only its ratio, 1.
    # Nash bargain: the benefit ub is taken as given by both sides (period-by-period bargain).
    "nash_ub_given": True,
    # Benefit term ro*wbar: wbar is the initial steady-state wage, fixed (Annex 1, printed p. 29: "a constant").
    "wbar_rule": "initial_wage",
    # Budget neutrality: the labor tax pays rrat*w*u only (ro*wbar is home production, not a public outlay).
    "tax_pays_ro": False,
    # Smaller scenario (printed p. 31): "about half the magnitude" read as half the percentage rise.
    "smaller_rule": "half_pct",            # alternative (diagnostic): "half_multiple" (Ahat = 2)
}
