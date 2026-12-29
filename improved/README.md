# Steady states of the automation model of IMF SDN/2024/002, written from the note

The report is [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/model.py`: the production side (nested CES sectors, Cobb-Douglas final good) and the labor market (worker values, value of a job,
  free entry, Nash wage, benefit rule, budget-neutral labor tax) in steady state.
- `code/settings.py`: each choice the note leaves open, as a named switch with its place in the note. `theta_m_rule`: `remainder` (the
  form fixed before the run) or `calibrated` (the form chosen after the miss); `run_all.py` runs both. The full list is `out/choices.tsv`.
- `code/run_all.py`: the one command, `python3 code/run_all.py inputs [out]`. It runs the baseline (productivity of automated capital up
  300 percent) and the smaller scenario, then the checks, tests and diagnostics in `test/`.
- `inputs/parameters.json`: the values printed in the note, each with its page. `inputs/SOURCES.tsv`: where they come from.
- `test/targets.json`: the numbers printed in the note or read off its figures, used only by `test/check.py`.
- `log/frozen.txt`: the main number, the match rule, every choice and the tests, written before the first run, with dated additions.
