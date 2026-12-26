# PR #390 `ACrowd::Heading` cost on `crowd_700`

Measured on 25 December 2026 before and after PR #390 (`8dfbcfee`) on the same Linux cloud VM. Findings only; no code change was made.

## Note on what is preserved vs. missing

This file records the exact summary measurements taken on 25 December 2026 and reported in chat. The temporary per-run stdout/CSV files in `/tmp/bench390` were cleaned up immediately after the run, so individual per-run timestamps are missing; only the aggregated results below remain.

## Verdict

The extra walking-grid lookups added by PR #390 in `ACrowd::Heading` cost **`+0.46 ms` (`+0.020%`)** of the 20-second `crowd_700` simulation loop — roughly **50× below** the 1% threshold — and **`+3.43 ms` (`+0.009%`)** across a full 30-wave Coast Easy round. No code change was needed.

## Measurements

### 1. Whole-run ABBA benchmark (`crowd_700`, `-SpeedSeconds=20`, 10 ABBA pairs = 20 runs)

| Metric | Before PR #390 | After PR #390 | Difference |
|---|---:|---:|---:|
| Alive surfers | 700 | 702 | +2 |
| Sim loop median | 2.455 s | 2.480 s | +1.02% median / +1.58% mean |
| Paired scatter (10 ABBA pairs) | — | — | Paired SD 5.01%, SE ±1.58% (within noise) |
| Wall-clock median | — | — | −0.97% |

### 2. Direct `std::chrono::steady_clock` probe around `ACrowd::Heading`

To separate the true cost of `ACrowd::Heading` from whole-run noise:

| Workload | `ACrowd::Heading` calls | Before PR #390 | After PR #390 | Delta | Share of sim loop |
|---|---:|---:|---:|---:|---:|
| `crowd_700` (`-SpeedSeconds=20`) | 4,557 | 3.45–3.59 ms | 3.92–4.00 ms | **+0.46 ms** | **+0.020%** |
| Full 30-wave Coast Easy round | — | — | — | **+3.43 ms** | **+0.009%** |
