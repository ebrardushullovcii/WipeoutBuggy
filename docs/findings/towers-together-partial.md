# Towers together (partial wrap-up — unfinished)

**Partial wrap-up archive by an agent, 26 December 2026.** Not decided by the owner; no pull request opened.

**What is missing:** Only the `pairs` and `reactions` suites (`259` runs at `120` FPS, `Coast` `Medium`, `seed 1`) were completed before the job was paused and later wrapped up; the `merged` and `triples` suites were never run, no ranked analysis report was written, and the saved `259` runs were measured on commit `10af01e5` (before PR #406 tower upgrade fixes, PR #412 `RampTower` fix, and PR #430/#434 `crowd.json`/`merged.json`/`wildlife.json`/`items.json` harness fixes), so all suites should be re-run on `next` (`5e98fd65` or newer).

## Files preserved on this branch

- `harness/towers_together.py` — complete one-command benchmark runner for all four suites (`pairs`, `merged`, `triples`, `reactions`) at `120` FPS:
  ```bash
  python3 harness/towers_together.py
  ```
- `harness/counts/vm13-towers-together-pairs-reactions.json` — raw JSON of the `259` completed runs (`pairs` + `reactions` suites) captured on commit `10af01e5` at `120` FPS (`Coast` `Medium`, `seed 1`).
