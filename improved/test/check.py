"""Compare results with the note's numbers. Usage: python3 test/check.py <results.json> <out folder>
Rule (frozen): within 4 percent in levels, same direction, and, for printed numbers of one or two digits,
rounds to the printed digits. Figure readings (by eye) get the 4 percent band only and are marked weaker."""
import json
import os
import sys


def get(d, key):
    for k in key.split("."):
        d = d[k]
    return d


def judge(val, t):
    if "range" in t:
        lo, hi = t["range"]
        return lo <= val <= hi, "in [%g, %g]" % (lo, hi)
    tgt = t["target"]
    band = abs(val - tgt) <= 0.04 * abs(tgt) and (val > 0) == (tgt > 0)
    if t.get("digits") is None:
        return band, "within 4 percent"
    rounds = round(val, t["digits"]) == round(tgt, t["digits"])
    return band and rounds, "within 4 percent and rounds to %s" % tgt


def main():
    res = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    here = os.path.dirname(os.path.abspath(__file__))
    targets = json.load(open(os.path.join(here, "targets.json")))
    lines, verdicts = [], []
    blocks = [("FROZEN FORM (automated-capital share 0.04, the remainder; the result of record)", res, "")]
    if "calibrated" in res:
        blocks.append(("CALIBRATED FORM, CHOSEN AFTER THE MISS (automated-capital share %.4f, set by the printed -20 percent; "
                       "C1 is its calibration target, not a check)" % res["calibrated"]["settings"]["theta_m_calibrated"],
                       res["calibrated"], "calibrated "))
    for title, r, tag in blocks:
        lines.append("# " + title)
        for name, t in targets.items():
            if name.startswith("_"):
                continue
            val = get(r, t["key"])
            ok, rule = judge(val, t)
            tgt = t.get("target", t.get("range"))
            state = "PASSED" if ok else "FAILED"
            if tag and name == "C1":
                state = "TARGET (not a check)"
            lines.append("%s\t%s\tours %.4g\tnote %s (%s, %s)\t%s\t%s" % (
                name, tag + t["key"], val, tgt, t["kind"], t["where"], rule, state))
            if name == "main":
                verdicts.append("MAIN NUMBER, %s: %s" % (title.split(" (")[0].lower(), "MATCH" if ok else "MISS"))
    with open(os.path.join(out, "checks.txt"), "w") as fh:
        fh.write("\n".join(lines) + "\n" + "\n".join(verdicts) + "\n")
    print("\n".join(lines))
    print("\n".join(verdicts))


if __name__ == "__main__":
    main()
