"""One command: python3 code/run_all.py <inputs folder> [<out folder>]
Computes the steady-state changes of the baseline and the smaller scenario, then runs the checks in test/."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from model import Model  # noqa: E402
from settings import SETTINGS  # noqa: E402


def ahat_from(par, settings, smaller=False):
    pct = par["shock_pct"]["value"]
    if smaller:
        frac = par["smaller_shock_fraction"]["value"]
        if settings["smaller_rule"] == "half_pct":
            return 1.0 + frac * pct / 100.0
        if settings["smaller_rule"] == "half_multiple":
            return frac * (1.0 + pct / 100.0)
        raise ValueError(settings["smaller_rule"])
    if settings["ahat_rule"] == "one_plus_pct":
        return 1.0 + pct / 100.0
    if settings["ahat_rule"] == "pct_as_multiple":   # planted-error mode for the tests
        return pct / 100.0
    raise ValueError(settings["ahat_rule"])


def calibrate_theta_m(par, settings):
    """Form chosen after the miss: the initial cost share of automated capital (traditional capital kept at its printed
    share, labor the rest) at which the baseline shock gives the printed fall of affected-sector employment."""
    from model import bisect
    target = par["sector1_employment_target_pct"]["value"]
    ahat = ahat_from(par, settings)

    def gap(tm):
        s = dict(settings); s["theta_m_rule"] = tm
        return Model(par, s).scenario(ahat)["sector1_employment_pct"] - target
    return bisect(gap, 0.005, 0.08, tol=1e-12)  # 0.08 still has a steady state (diagnostics)


def run(inputs, settings=None, par_override=None):
    settings = dict(SETTINGS if settings is None else settings)
    path = os.path.join(inputs, "parameters.json")
    if not os.path.exists(path):
        sys.exit("STOP: input missing: %s" % path)
    par = json.load(open(path))
    for k, v in (par_override or {}).items():
        par[k] = {"value": v}
    if settings["theta_m_rule"] == "calibrated":
        settings["theta_m_calibrated"] = calibrate_theta_m(par, settings)
        settings["theta_m_rule"] = settings["theta_m_calibrated"]
    m = Model(par, settings)
    base = m.scenario(ahat_from(par, settings))
    small = m.scenario(ahat_from(par, settings, smaller=True))
    return dict(settings=settings, baseline=base, smaller=small)


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: python3 code/run_all.py <inputs folder> [<out folder>]")
    inputs = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "out")
    os.makedirs(out, exist_ok=True)
    res = run(inputs)                      # frozen form: the first result
    cal = dict(SETTINGS); cal["theta_m_rule"] = "calibrated"
    res["calibrated"] = run(inputs, cal)   # form chosen after the miss: a second block
    with open(os.path.join(out, "results.json"), "w") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
    b = res["baseline"]
    print("frozen form (automated-capital share 0.04): wage %+.2f%%, sector-1 employment %+.2f%%, output %+.2f%%" %
          (b["wage_pct"], b["sector1_employment_pct"], b["output_pct"]))
    c = res["calibrated"]
    print("calibrated form, chosen after the miss (share %.4f): wage %+.2f%%, sector-1 employment %+.2f%%, output %+.2f%%" %
          (c["settings"]["theta_m_calibrated"], c["baseline"]["wage_pct"], c["baseline"]["sector1_employment_pct"],
           c["baseline"]["output_pct"]))
    tdir = os.path.join(HERE, "..", "test")
    rc = subprocess.call([sys.executable, "-I", os.path.join(tdir, "check.py"), os.path.join(out, "results.json"), out])
    rc |= subprocess.call([sys.executable, "-I", os.path.join(tdir, "test_model.py"), inputs, out])
    rc |= subprocess.call([sys.executable, "-I", os.path.join(tdir, "diagnostics.py"), inputs, out])
    sys.exit(rc)


if __name__ == "__main__":
    main()
