"""Steady states of the two-sector automation model of Annex 1 of IMF SDN/2024/002, written from the note.

Only the initial and new steady states are computed (the main number is a steady-state change).
Equations: see log/frozen.txt section 3. No value of a result is typed here.
"""
import math


def bisect(fun, lo, hi, tol=1e-13, it=300):
    flo = fun(lo)
    fhi = fun(hi)
    if flo * fhi > 0:
        raise ValueError("no sign change in [%g, %g]: %g %g" % (lo, hi, flo, fhi))
    for _ in range(it):
        mid = 0.5 * (lo + hi)
        fm = fun(mid)
        if fm == 0 or hi - lo < tol:
            return mid
        if flo * fm < 0:
            hi, fhi = mid, fm
        else:
            lo, flo = mid, fm
    return 0.5 * (lo + hi)


def ces_hat(shares, hats, elas):
    """Relative change of a CES unit cost: (sum share_j * hat_j^(1-elas))^(1/(1-elas)), shares sum to 1."""
    tot = sum(shares)
    val = sum(s / tot * h ** (1.0 - elas) for s, h in zip(shares, hats))
    return val ** (1.0 / (1.0 - elas))


class Model:
    def __init__(self, par, settings):
        self.p = {k: v["value"] for k, v in par.items() if not k.startswith("_")}
        self.s = dict(settings)
        p = self.p
        self.th_n = p["labor_share"]
        self.th_k = p["trad_capital_share"]
        rule = self.s["theta_m_rule"]
        self.th_m = 1.0 - self.th_n - self.th_k if rule == "remainder" else float(rule)
        if rule != "remainder":  # diagnostics: traditional capital stays at its printed share, labor takes the rest
            self.th_n = 1.0 - self.th_k - self.th_m
        if self.th_m <= 0:
            raise ValueError("share of automated capital must be positive")

    # ---------- production side ----------
    def sector_cost_hat(self, xhat, ahat):
        p = self.p
        cv = ces_hat([self.th_n, self.th_m], [xhat, 1.0 / ahat], p["eta_im"])
        c = ces_hat([self.th_k, self.th_n + self.th_m], [1.0, cv], p["eta_i"])
        return c, cv

    def new_shares(self, xhat, ahat):
        """Cost shares (labor, traditional capital, automated capital) of a sector after the change."""
        p = self.p
        c, cv = self.sector_cost_hat(xhat, ahat)
        tv = self.th_n + self.th_m
        sv = tv * (cv / c) ** (1.0 - p["eta_i"])
        sk = self.th_k * (1.0 / c) ** (1.0 - p["eta_i"])
        sn_in_v = self.th_n / tv * (xhat / cv) ** (1.0 - p["eta_im"])
        sm_in_v = self.th_m / tv * ((1.0 / ahat) / cv) ** (1.0 - p["eta_im"])
        return sn_in_v * sv, sk, sm_in_v * sv

    def frontier_xhat(self, ahat1, ahat2=1.0):
        vs = self.p["varsigma"]

        def g(xhat):
            c1, _ = self.sector_cost_hat(xhat, ahat1)
            c2, _ = self.sector_cost_hat(xhat, ahat2)
            return vs * math.log(c1) + (1 - vs) * math.log(c2)
        return bisect(g, 0.2, 20.0)

    # ---------- labor market ----------
    def lm(self, f):
        p = self.p
        theta = (f / p["mbar"]) ** (1.0 / (1.0 - p["mu"]))
        q = f / theta
        n = f / (p["rho"] + f * (1.0 - p["rho"]))
        return theta, q, n, 1.0 - n

    def tax(self, w, n, u, wbar):
        p = self.p
        outlay = p["rrat"] * w * u + (p["ro"] * wbar * u if self.s["tax_pays_ro"] else 0.0)
        return outlay / (w * n)

    def nash_resid(self, w, f, wbar):
        p = self.p
        _, q, n, u = self.lm(f)
        tau = self.tax(w, n, u, wbar)
        ub = p["rrat"] * w + p["ro"] * wbar
        J = p["kappa"] / q
        surplus_w = ((1 - tau) * w - ub) / (1 - p["beta"] * (1 - p["rho"]) * (1 - f))
        dw = (1 - tau) if self.s["nash_ub_given"] else (1 - tau - p["rrat"])
        return p["psi"] * dw * J - (1 - p["psi"]) * surplus_w

    def wage_from_J(self, x, f):
        p = self.p
        _, q, _, _ = self.lm(f)
        return x - p["kappa"] / q * (1 - p["beta"] * (1 - p["rho"]))

    def root_f(self, fun):
        """Root in f of the Nash condition. The condition can change sign twice on (0, 1): a second root at
        very low f, where J is tiny and the wage sits at x. The steady state is the root reached from the
        initial one (the crossing from below to above nearest to the calibrated f0), found on a grid then bisected."""
        grid = [0.01 + 0.98 * i / 980 for i in range(981)]
        vals = [fun(g) for g in grid]
        roots = [(grid[i], grid[i + 1]) for i in range(len(grid) - 1) if vals[i] < 0 <= vals[i + 1]]
        if not roots:
            raise ValueError("no steady state with f in (0.01, 0.99)")
        lo, hi = min(roots, key=lambda r: abs(r[0] - self.p["f0"]))
        return bisect(fun, lo, hi)

    def initial(self):
        p = self.p
        f0 = p["f0"]
        # w0 solves the Nash condition with wbar = w0 (the condition is linear in w)
        w0 = bisect(lambda w: self.nash_resid(w, f0, w), 1e-6, 100.0)
        _, q0, n0, u0 = self.lm(f0)
        x0 = w0 + p["kappa"] / q0 * (1 - p["beta"] * (1 - p["rho"]))
        tau0 = self.tax(w0, n0, u0, w0)
        ub0 = p["rrat"] * w0 + p["ro"] * w0
        return dict(f=f0, q=q0, n=n0, u=u0, w=w0, x=x0, tau=tau0, ub=ub0,
                    mbar_implied=math.sqrt(f0 * q0), kappa_over_w=p["kappa"] / w0,
                    cons_loss=1 - ub0 / ((1 - tau0) * w0))

    def steady(self, x, wbar):
        p = self.p
        f = self.root_f(lambda f: self.nash_resid(self.wage_from_J(x, f), f, wbar))
        w = self.wage_from_J(x, f)
        _, q, n, u = self.lm(f)
        tau = self.tax(w, n, u, wbar)
        ub = p["rrat"] * w + p["ro"] * wbar
        return dict(f=f, q=q, n=n, u=u, w=w, x=x, tau=tau, ub=ub)

    # ---------- a scenario ----------
    def scenario(self, ahat):
        p = self.p
        vs = p["varsigma"]
        s0 = self.initial()
        xhat = self.frontier_xhat(ahat)
        wbar = s0["w"] if self.s["wbar_rule"] == "initial_wage" else None
        if wbar is None:  # planted-error mode: benefit indexed to the new wage
            f = self.root_f(lambda f: self.nash_resid(self.wage_from_J(xhat * s0["x"], f), f,
                                                      self.wage_from_J(xhat * s0["x"], f)))
            w = self.wage_from_J(xhat * s0["x"], f)
            s1 = self.steady(xhat * s0["x"], w)
        else:
            s1 = self.steady(xhat * s0["x"], wbar)
        n1_sh, _, _ = self.new_shares(xhat, ahat)
        n2_sh, _, _ = self.new_shares(xhat, 1.0)
        lab0 = self.th_n  # both sectors at the start
        lab_new = vs * n1_sh + (1 - vs) * n2_sh
        # employment by sector: n_i proportional to theta_ni * vs_i (same x, revenue shares fixed by Cobb-Douglas)
        n_sec1_0 = s0["n"] * vs
        n_sec1_1 = s1["n"] * vs * n1_sh / lab_new
        yhat = (s1["n"] / s0["n"]) * xhat * lab0 / lab_new
        return dict(
            ahat=ahat, xhat=xhat,
            wage_pct=100 * (s1["w"] / s0["w"] - 1),
            sector1_employment_pct=100 * (n_sec1_1 / n_sec1_0 - 1),
            unemployment_pp=100 * (s1["u"] - s0["u"]),
            cons_unemployed_pct=100 * (s1["ub"] / s0["ub"] - 1),
            output_pct=100 * (yhat - 1),
            sector1_labor_share_pp=100 * (n1_sh - lab0),
            total_labor_share_pp=100 * (lab_new - lab0),
            initial=s0, new=s1)
