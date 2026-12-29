"""Diagnostics declared in log/frozen.txt before the run (section 5). Not alternatives for a match.
Usage: python3 test/diagnostics.py <inputs folder> <out folder>"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "code"))
from run_all import run  # noqa: E402
from settings import SETTINGS  # noqa: E402

cases = [("frozen choices", {}), ("theta_m = 0.01", {"theta_m_rule": 0.01}), ("theta_m = 0.08", {"theta_m_rule": 0.08}),
         ("theta_m = 0.03 (second check: rounding of the printed 61 and 35)", {"theta_m_rule": 0.03}),
         ("theta_m = 0.05 (second check: rounding of the printed 61 and 35)", {"theta_m_rule": 0.05}),
         ("Nash with ub moving with today's wage", {"nash_ub_given": False}), ("tax also pays ro*wbar", {"tax_pays_ro": True}),
         ("smaller scenario read as Ahat = 2", {"smaller_rule": "half_multiple"})]
lines = []
for name, ch in cases:
    s = dict(SETTINGS); s.update(ch)
    try:
        r = run(sys.argv[1], s)
        b, m = r["baseline"], r["smaller"]
        lines.append("%s\twage %+.2f%%\tsector-1 employment %+.2f%%\tunemployment %+.2f pp\tsmaller: output %+.2f%%, sector-1 labor share %+.2f pp, total %+.2f pp"
                     % (name, b["wage_pct"], b["sector1_employment_pct"], b["unemployment_pp"], m["output_pct"],
                        m["sector1_labor_share_pp"], m["total_labor_share_pp"]))
    except ValueError as e:
        lines.append("%s\tno steady state: %s" % (name, e))
open(os.path.join(sys.argv[2], "diagnostics.txt"), "w").write("DIAGNOSTICS (declared before the run; not used for the match)\n" + "\n".join(lines) + "\n")
print("\n".join(lines))
