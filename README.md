# Improvement of "Broadening the Gains from Generative AI: The Role of Fiscal Policies" (Brollo, Dabla-Norris, de Mooij, Garcia-Macia, Hanappi, Liu and Nguyen)

IMF Staff Discussion Note SDN/2024/002, June 2024.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the note
by the census project, for the initial and new steady states of the note's two-sector automation model (Annex 1), run on the parameters printed
in Annex Table 1.1. It gives the change in the wage that the note reports as "about 15 percent" (printed p. 9), with checks against the other
numbers the note prints. Everything is in `improved/`. It holds none of the authors' materials and no data.

## Where to get the original materials

- **The note**: https://www.imf.org/-/media/files/publications/sdn/2024/english/sdnea2024002.pdf. The authors published no code and no data
  for the model. Section 2 of the report lists the places searched.
- **Inputs**: none downloaded. The parameters are typed from Annex 1 and Annex Table 1.1 of the note, each with its page, in
  `improved/inputs/parameters.json`.

## Running

Python 3, standard library only. From `improved/`:

    python3 code/run_all.py inputs

It runs two forms and prints both: the form fixed before the run (automated-capital share 4 percent, a miss) and a form chosen after the miss
(the share set by the note's printed 20 percent fall of affected-sector employment, a match). It writes `out/results.json`, `out/checks.txt` (each number against the note), `out/tests.txt` (unit tests and
planted errors) and `out/diagnostics.txt` (other readings of the choices the note leaves open). The run takes a few seconds.

**30 December 2026.** The mark "form chosen after the miss" was dropped: under the census project's match rule since 29 December 2026 (within 10 percent of the printed number, same direction) the form fixed before the run matches on its own, and the level, 5 of 6, rests on it. The form found afterwards stays on record as a diagnostic. See the note of 30 December 2026 in the report.
