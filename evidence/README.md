# Evidence from the live runs

- `summary-<time>.md` / `.csv`: one file per batch, in the order they were run.
  1. `184049`: v1 baseline on the original 15 (Playwright defaults).
  2. `191551`: same 14 sites (minus the one already confirmed) in clean mode.
  3. `193009`: rerun of the 8 still not confirmed, after form fixes.
  4. `194002`: holdout 1, seven sites never seen before.
  5. `194958`: rerun of holdout 1 misses plus hendrick.
  6. `195856`: holdout 2, five unseen sites.
  7. `201837`: retry of three Dealer.com misses.
  8. `202250`: holdout 3, four unseen sites.
  9. `203838`: final retry of the three Dealer.com misses.
- `diagnose/`: `--diagnose` output (status, page title and `navigator.webdriver` per client) that showed the bot walls were reacting to the automation fingerprint, not the network.
- `confirmed-screenshots/`: the page right after the submit, for every dealer that confirmed.

Full per-run folders (every step's screenshot, `result.json`, HTML on failure) are written to `runs/` and are not committed.
