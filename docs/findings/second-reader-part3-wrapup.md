# Second reader audit — Part 3 partial notes (wrap-up)

**Partial findings by a second agent, 25–26 December 2026.** Saved on wrap-up from the state reached at the daily machine-time cutoff; no further reading, fixes, or harness runs were performed after the wrap-up instruction. Notes below were read against `origin/next` at **`5dddf5b7`** and committed on a wrap-up branch from newest `origin/next` at **`5e98fd65`**.

**What is missing:** Only PR `#438` (full diff audit) and the `DoesPackageExist` caller check on merged PR `#434` were completed before stopping. PRs **`#440`, `#441`, `#442`, `#443`, `#444`, `#445`, `#446`**, the updated **`#428`**, and the **list of earlier `docs/findings/` reports needing replay after `#434`** were **not** audited yet (for `#440`–`#445` and `#428`, only PR titles/summaries/file lists were fetched; `#446` was never fetched).

---

## 1. Completed — PR `#438` (`Fix second-reader saving and settings bugs`, read against `5dddf5b7`)

- **Verdict:** **SOUND — safe to merge and ship.**
- **Files audited in full:** `Game/Source/WipeoutBuggy/SafeFile.cpp`, `RoundSave.cpp`, `TunePanel.h`, `TunePanel.cpp`, `GameSettings.cpp`, and `harness/Saves.cpp` (4 new forked regression tests; CI green on `check` and `limits`, `48/48` `saves`).
- **Commit-by-commit check:**
  1. **`SafeFile.cpp` (`L52`, `L80-86`, `L113`) — PR `#332` fix:**
     - Deletes leftover `.new` beside a healthy main file on `EFound::Good` (`!bPretendFull`) and unlinks `.new` on failed `Save()` `Move`.
     - Leaves `bMainGood = false` during `EFound::Backup` recovery so an immediate post-recovery `Save()` (such as `UProfile::Initialize()`) does not overwrite `.previous`; the subsequent successful `Save()` re-arms `bMainGood = true`.
     - Deletes `.new` on failed backup-heal `Move` only when `!bIsNew` (preserving `.new` if it was the only valid copy on disk).
  2. **`RoundSave.cpp` (`L189`, `L200-213`, `L562`) — PR `#335` fix:**
     - Clamps `Cleared()`/`Line()` to `MostExtra` (endless) / `100` (normal).
     - `ResultOf()` is only called for non-endless rounds (`Worth()` at `L213` and `CashIn()` at `L227` return/handle endless rounds first). Validates `R.Map`, derives `MaxWaves` for `SavedMode` via `TGuardValue<FName>`, rejects `RawWaves <= 0 || RawWaves > MaxWaves || RawCleared <= 0 || RawCleared >= RawWaves`, and forces `R.bEndBoss = false`.
     - `Load()` merges loop reads `one`/`two` with `Whole(..., Here.Num() - 1, -1, -1)` (verified against `RoundSave.cpp:58`: `Whole()` clamps to `[Least, Most]`, so even `Here.Num() == 0` yields `-1`, which fails `IsValidIndex` cleanly).
  3. **`TunePanel.h`, `TunePanel.cpp` — PR `#338` fix:**
     - Widens `CamFov` bounds to `[Least - 20.0, Most + 20.0]` (`[30, 140]`), matching `TunePages.cpp:113` (`50..120`) shifted by Settings FOV (`-20..+20`).
     - `HasTuneData` checks `setups`, `changed`, `setup`, `cars`, `other`, matching every key written by `UTunePanel::Save()` (`TunePanel.cpp:573-595`) plus legacy `changed`, so empty `{}` falls back to `.new`/`.copy`.
     - Moves `TuningBounds`, `LineBounds`, and `ChoiceCounts` from file-statics to `UTunePanel` members cleared in `Deinitialize()`; guards empty `Set` in `Choice()`/`Switch()`; skips empty-option choices during `Load()`.
     - *Non-blocking parity note (not fixed):* `UTunePanel::Save()` (`TunePanel.cpp:607`) still does not delete `New` on a failed `Files.Move(*Main, *New)` (unlike `SafeFile.cpp:113`), and `UTunePanel::Load()` does not remove a stale `.new` beside a healthy main file.
  4. **`GameSettings.cpp` (`L113-127`) — PR `#337` fix:**
     - Adds missing, empty, oversized (`>= NAME_SIZE`), and invalid/stick/wrong-device non-fixed button entries to `Unknown` so the conflict-resolution loop prevents duplicate keybinds.
- **Traps checked:**
  - **Trap #1 (MSVC C4458 shadowing):** Zero instances (`-Werror=shadow` CI green; renamed inner `One` to `Entry` in `TunePanel.cpp:530`; verified zero `#if !WB_HARNESS`/`WITH_EDITOR`/`UE_TEST_WINDOWS` blocks in all 5 touched files).
  - **Trap #3 (overlap):** PR `#436` (`FirstHour`) also edits `RoundSave.cpp:200` (`R.bShort`), so whichever merges second needs a 1-line rebase there (`#438`'s `WaveList(R.Map)` already supports `SavedMode == "First"`).

---

## 2. Partially checked — PR `#434` as merged (`5dddf5b7`)

- **What was checked (`DoesPackageExist` callers vs `HasAsset_()` breadth):**
  - Verified the live `DoesPackageExist` callers in `Game/Source/WipeoutBuggy/`:
    - `CarModels.cpp:130`: `FCarModel::Ready()` checks `FString(C.Folder) + TEXT("Body")` (`/Game/Art/Buggy/Body` or `/Game/Art/Cars/<Name>/Body`).
    - `Profile.cpp:251`: `UProfile::InGame("Driver", Name)` checks `ABuggyPawn::DriverFolder(Name) + TEXT("Driver")`.
    - `MenuRaces.cpp:39`: checks `T->Level()` (`/Game/Maps/...`).
    - `Crowd.cpp:351`: checks `/Game/Art/Crowd/<AssetName>`.
    - `MenuPrep.cpp:41`: checks `/Game/Art/Screens/<Small>` (stays `false` in `HasAsset_()`).
  - **Confirmed caveat (not fixed):** Because `HasAsset_()` (`harness/Assets.cpp`) returns `true` for *every* `/Game/Maps/*`, `/Game/Art/Cars/*/Body`, and `/Game/Art/Drivers/*/Driver` path, it reports `true` even for unbuilt/`Ready=False` cars, drivers, and races in the harness rather than restricting to the imported set.
- **What was NOT checked on `#434`:** Did not finish auditing the PC-exported `harness/art/*.json` contents, `harness/Rounds.cpp` `--wrap` asset-miss hooks, or `harness/smoke_check.py`.

---

## 3. Not read yet (stopped before auditing diffs)

The following items from Part 3 were **not** audited before wrap-up:

- **PR `#440`** (`Threading audit: fix 9 concurrency/lifecycle bugs and add docs/findings/threading.md`) — only PR summary and file list fetched; none of the 9 C++ diffs (`BuggyPawn`, `BuggySim`, `DrainFlood`, `EngineSound`, `FilmTape`, `FrameBlackBox`, `RaceRival`, `SoundBoard`, `ThreadWork`) or `harness/harness.py` were audited.
- **PR `#441`** (`Fix MaxVolume smoke check to test against high-HP SurferKitchen`) — only summary fetched; diff not read.
- **PR `#442`** (`Classic bosses run moves, armor, and clip-timed attacks without baked art or clips`, `BossMoves.cpp`, `Crowd.cpp`) — only summary fetched; diff not read (note: overlaps `#434`'s `crowd.json` domain — needs Trap #2/#3 check if resumed).
- **PR `#443`** (`Harness: per-step state checksums and harness determinism fixes`) — only summary fetched; diff not read.
- **PR `#444`** (`Add RouteFinder grid-growth regression test and harden MaxAct Hear() cache`) — only summary fetched; diff not read.
- **PR `#445`** (`Static analysis report, one-command runner, and CI recommendations`) — only summary fetched; diff not read.
- **PR `#446`** — not fetched or read at all.
- **PR `#428`** (`fix/tower-upgrade-overwrites`) — had not yet been updated when checked (`updatedAt=2026-12-25T10:22:28Z`); re-review after VM 6's update was not done.
- **Post-`#434` replay list:** Scanning all reports in `docs/findings/*.md` to list which earlier findings rested on classic bosses, the 9 special-job enemies, the 6 original small surprises, merged-tower sockets, or `items.json` throw timings that were inactive before `#434` was **not started**.

---

## What was tested and what was not tested

- **Tested:** Code-level audit of PR `#438` (`SafeFile.cpp`, `RoundSave.cpp`, `TunePanel.{h,cpp}`, `GameSettings.cpp`, `harness/Saves.cpp`) and `DoesPackageExist` caller grep for PR `#434` against `origin/next` `5dddf5b7`.
- **Not tested:** No harness builds, scenario runs, or diff reviews of `#440`–`#446` / updated `#428` were run in Part 3.
