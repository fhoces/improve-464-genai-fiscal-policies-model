"""Unit tests and planted errors. Usage: python3 test/test_model.py <inputs folder> <out folder>
Each planted error must move the wage (by more than 0.6 points), the sector-1 employment change (0.8) or the
unemployed's consumption (1.0, check C3a) away from the frozen run."""
import json
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "code"))
from model import Model  # noqa: E402
from run_all import run  # noqa: E402
from settings import SETTINGS  # noqa: E402

inputs, out = sys.argv[1], sys.argv[2]
par = json.load(open(os.path.join(inputs, "parameters.json")))
lines, bad = [], 0


def rep(name, ok, detail):
    global bad
    bad += 0 if ok else 1
    lines.append("%s\t%s\t%s" % (name, "PASSED" if ok else "FAILED", detail))


m = Model(par, SETTINGS)
s0 = m.initial()
r1 = m.scenario(1.0)
rep("unit: Ahat = 1 gives no change", abs(r1["xhat"] - 1) < 1e-9 and abs(r1["wage_pct"]) < 1e-6 and abs(r1["sector1_employment_pct"]) < 1e-6,
    "xhat %.12f, wage %.2e, sector-1 employment %.2e" % (r1["xhat"], r1["wage_pct"], r1["sector1_employment_pct"]))
rep("unit: new steady state at Ahat = 1 has f = f0", abs(r1["new"]["f"] - par["f0"]["value"]) < 1e-8, "f %.10f" % r1["new"]["f"])
sh = m.new_shares(1.0, 1.0)
rep("unit: shares at no change are the inputs", abs(sh[0] - 0.61) < 1e-12 and abs(sum(sh) - 1) < 1e-12, str(sh))
sh4 = m.new_shares(m.frontier_xhat(4.0), 4.0)
rep("unit: shares after the change add to 1", abs(sum(sh4) - 1) < 1e-12, "%.15f" % sum(sh4))

base = run(inputs)["baseline"]


def planted(name, settings=None, override=None):
    s = dict(SETTINGS); s.update(settings or {})
    try:
        b = run(inputs, s, override)["baseline"]
        moved = abs(b["wage_pct"] - base["wage_pct"]) > 0.6 or abs(b["sector1_employment_pct"] - base["sector1_employment_pct"]) > 0.8 \
            or abs(b["cons_unemployed_pct"] - base["cons_unemployed_pct"]) > 1.0
        rep("planted: " + name, moved, "wage %+.2f%% (frozen %+.2f), sector-1 employment %+.2f%% (frozen %+.2f), unemployed consumption %+.2f%% (frozen %+.2f): caught=%s"
            % (b["wage_pct"], base["wage_pct"], b["sector1_employment_pct"], base["sector1_employment_pct"],
               b["cons_unemployed_pct"], base["cons_unemployed_pct"], moved))
    except ValueError as e:
        rep("planted: " + name, True, "run stops: %s (caught)" % e)


planted("labor and traditional capital shares swapped", override={"labor_share": 0.35, "trad_capital_share": 0.61})
planted("elasticities eta_im and eta_i swapped", override={"eta_im": 0.5, "eta_i": 2.5})
planted("wbar indexed to the new wage", {"wbar_rule": "new_wage"})
planted("300 percent read as a multiple of 3", {"ahat_rule": "pct_as_multiple"})
planted("final-good share of the shocked sector 0.25 instead of 0.5", override={"varsigma": 0.25})
open(os.path.join(out, "tests.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
print("failures:", bad)
sys.exit(1 if bad else 0)
