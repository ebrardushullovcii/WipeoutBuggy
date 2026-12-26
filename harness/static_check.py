#!/usr/bin/env python3
"""One-command static analysis over Game/Source/WipeoutBuggy as the harness builds it.

Default (fast, zero-flood):
    python3 harness/static_check.py

PR-diff mode (fast compiler check + curated clang-tidy on changed .cpp files):
    python3 harness/static_check.py --changed origin/next

Full four-tool audit (clang++, g++, cppcheck, full bugprone/performance/clang-analyzer):
    python3 harness/static_check.py --full
"""

import argparse
import concurrent.futures
import json
import re
import shutil
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

from worker_limits import default_workers

REPO = Path(__file__).resolve().parent.parent
HARNESS = REPO / "harness"
GAME = REPO / "Game/Source/WipeoutBuggy"
BUILD = HARNESS / "build"
TIDY_CFG = HARNESS / "static-check.clang-tidy"

# Matches harness/Makefile: rendering-only files replaced by harness stubs.
EXCLUDED = {"PlantDraw.cpp", "FilmTape.cpp", "SpeedMaterials.cpp", "PooledMeshProxy.cpp"}

COMMON_FLAGS = [
    "-std=c++20",
    "-fms-extensions",
    "-O2",
    "-fno-exceptions",
    "-fno-math-errno",
    "-DWITH_EDITOR=0",
    "-DUE_TEST_WINDOWS=0",
    "-DUE_BUILD_SHIPPING=0",
    "-DWB_HARNESS=1",
    "-isystem",
    str(HARNESS / "engine"),
    "-isystem",
    str(BUILD / "inc"),
    "-I" + str(GAME),
    "-include",
    str(GAME / "WipeoutBuggyPCH.h"),
]

# Zero warnings on next across all 347 harness TUs (shadowing is already in harness/Makefile).
CLANG_CURATED_FLAGS = [
    "-Wall",
    "-Wextra",
    "-Wno-unused-parameter",
    "-Wno-missing-field-initializers",
    "-Wno-sign-compare",
    "-Wno-unused-lambda-capture",
    "-Wno-unused-variable",
    "-Wno-unused-const-variable",
    "-Wno-unused-function",
    "-Wno-bitwise-instead-of-logical",
    "-Wimplicit-fallthrough",
    "-Wrange-loop-construct",
    "-Wloop-analysis",
    "-Wunreachable-code-return",
    "-Wunreachable-code-break",
    "-Wshift-overflow",
    "-Wfloat-overflow-conversion",
    "-Wdivision-by-zero",
    "-Warray-bounds",
]

CLANG_AUDIT_FLAGS = [
    "-Wall",
    "-Wextra",
    "-Wswitch-enum",
    "-Wconditional-uninitialized",
    "-Wimplicit-fallthrough",
    "-Wrange-loop-construct",
    "-Wloop-analysis",
    "-Wtautological-compare",
    "-Wunreachable-code-return",
    "-Wunreachable-code-break",
    "-Wfloat-overflow-conversion",
    "-Wshift-overflow",
    "-Wdivision-by-zero",
    "-Warray-bounds",
]

GCC_CURATED_FLAGS = [
    "-Wall",
    "-Wextra",
    "-Wno-unused-parameter",
    "-Wno-missing-field-initializers",
    "-Wno-sign-compare",
    "-Wno-misleading-indentation",
    "-Wno-parentheses",
    "-Wno-unused-variable",
    "-Wno-unused-but-set-variable",
    "-Wduplicated-cond",
    "-Wlogical-op",
    "-Wnull-dereference",
    "-Wmaybe-uninitialized",
    "-Wimplicit-fallthrough",
]

GCC_AUDIT_FLAGS = [
    "-Wall",
    "-Wextra",
    "-Wduplicated-cond",
    "-Wlogical-op",
    "-Wnull-dereference",
    "-Wmaybe-uninitialized",
    "-Wimplicit-fallthrough",
    "-Wswitch-enum",
]

CPPCHECK_UE_DEFINES = [
    "-DUPROPERTY(...)=",
    "-DUFUNCTION(...)=",
    "-DUCLASS(...)=",
    "-DUSTRUCT(...)=",
    "-DUENUM(...)=",
    "-DGENERATED_BODY(...)=",
    "-DUMETA(...)=",
    "-DWIPEOUTBUGGY_API=",
    "-DTEXT(x)=x",
    "-DUE_LOG(...)=",
    "-Dcheck(...)=",
    "-Dcheckf(...)=",
    "-DTRACE_CPUPROFILER_EVENT_SCOPE(...)=",
    "-DDECLARE_STATS_GROUP(...)=",
    "-DSLATE_BEGIN_ARGS(...)=",
    "-DSLATE_END_ARGS(...)=",
]

TIDY_FULL_CHECKS = (
    "-*,bugprone-*,performance-*,clang-analyzer-*,"
    "-bugprone-easily-swappable-parameters,"
    "-clang-analyzer-optin.performance.Padding"
)
TIDY_FULL_CONFIG = "{CheckOptions: {bugprone-narrowing-conversions.WarnOnFloatingPointConversion: false}}"

DIAG_RE = re.compile(
    r".*?Game/Source/WipeoutBuggy/([^:]+):(\d+):\d+:\s+(warning|error):\s+(.+?)\s+\[([^\]]+)\]$"
)


def all_game_files() -> list[Path]:
    return sorted(p for p in GAME.glob("*.cpp") if p.name not in EXCLUDED)


def changed_game_files(base: str) -> list[Path]:
    cmd = ["git", "diff", "--name-only", f"{base}...HEAD", "--", "Game/Source/WipeoutBuggy/"]
    r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    if r.returncode != 0:
        r = subprocess.run(
            ["git", "diff", "--name-only", base, "--", "Game/Source/WipeoutBuggy/"],
            cwd=REPO,
            capture_output=True,
            text=True,
            check=True,
        )
    out = []
    for rel in r.stdout.splitlines():
        p = REPO / rel
        if p.suffix == ".cpp" and p.name not in EXCLUDED and p.exists():
            out.append(p)
    return sorted(set(out))


def ensure_generated_and_compdb(files: list[Path]) -> Path:
    BUILD.mkdir(parents=True, exist_ok=True)
    if not (BUILD / "inc").exists():
        subprocess.run(
            [sys.executable, str(HARNESS / "engine/generate.py"), str(GAME), str(BUILD)],
            cwd=REPO,
            check=True,
        )
    compdb = BUILD / "compile_commands.json"
    entries = [
        {
            "directory": str(REPO),
            "file": str(f),
            "arguments": ["clang++"] + COMMON_FLAGS + ["-c", str(f)],
        }
        for f in files
    ]
    compdb.write_text(json.dumps(entries, indent=1), encoding="utf-8")
    return compdb


def collect_unique(lines: list[str]) -> list[tuple[str, int, str, str, str]]:
    seen: set[tuple[str, int, str, str]] = set()
    out: list[tuple[str, int, str, str, str]] = []
    for line in lines:
        m = DIAG_RE.match(line)
        if not m:
            continue
        fn, ln, sev, msg, check = m.group(1), int(m.group(2)), m.group(3), m.group(4), m.group(5)
        key = (fn, ln, msg, check)
        if key in seen:
            continue
        seen.add(key)
        out.append((fn, ln, sev, msg, check))
    return sorted(out)


def run_compiler(compiler: str, flags: list[str], files: list[Path], jobs: int) -> int:
    if not shutil.which(compiler):
        print(f"[skip] {compiler} not found on PATH", file=sys.stderr)
        return 0
    t0 = time.time()

    def one(f: Path) -> tuple[int, str]:
        r = subprocess.run(
            [compiler] + COMMON_FLAGS + flags + ["-fsyntax-only", str(f)],
            cwd=REPO,
            capture_output=True,
            text=True,
        )
        return r.returncode, r.stderr

    lines: list[str] = []
    rc_fail = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as ex:
        for rc, err in ex.map(one, files):
            if rc != 0:
                rc_fail += 1
            if err:
                lines.extend(err.splitlines())

    diags = collect_unique(lines)
    counts = Counter(d[4] for d in diags)
    print(f"== {compiler} ({len(files)} TUs, {time.time() - t0:.1f}s): {len(diags)} unique diagnostics ==")
    for flag, n in counts.most_common():
        print(f"  {n:4d}  {flag}")
    for fn, ln, sev, msg, flag in diags[:80]:
        print(f"  {fn}:{ln}: {sev}: {msg} [{flag}]")
    if len(diags) > 80:
        print(f"  ... ({len(diags) - 80} more omitted)")
    return 1 if (rc_fail or diags) else 0


def run_cppcheck(files: list[Path], jobs: int) -> int:
    if not shutil.which("cppcheck"):
        print("[skip] cppcheck not found on PATH", file=sys.stderr)
        return 0
    t0 = time.time()
    cmd = (
        [
            "cppcheck",
            "--std=c++20",
            "--enable=warning,performance,portability",
            f"-j{jobs}",
            "--quiet",
            "--template={file}:{line}:{column}: {severity}: {message} [{id}]",
        ]
        + CPPCHECK_UE_DEFINES
        + [str(f) for f in files]
    )
    r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    raw = [ln for ln in r.stderr.splitlines() if "Game/Source/WipeoutBuggy/" in ln]
    print(f"== cppcheck ({len(files)} TUs, {time.time() - t0:.1f}s): {len(raw)} lines ==")
    for ln in raw[:80]:
        print(f"  {ln}")
    if len(raw) > 80:
        print(f"  ... ({len(raw) - 80} more omitted)")
    return 1 if raw else 0


def run_clang_tidy(files: list[Path], jobs: int, full_profile: bool) -> int:
    if not shutil.which("clang-tidy"):
        print("[skip] clang-tidy not found on PATH", file=sys.stderr)
        return 0
    if not files:
        print("== clang-tidy: 0 target files ==")
        return 0
    t0 = time.time()

    def one(f: Path) -> str:
        cmd = ["clang-tidy", "-p", str(BUILD)]
        if full_profile:
            cmd += [
                f"-checks={TIDY_FULL_CHECKS}",
                f"-config={TIDY_FULL_CONFIG}",
                "-header-filter=Game/Source/WipeoutBuggy/.*",
            ]
        else:
            cmd += [f"--config-file={TIDY_CFG}"]
        cmd.append(str(f))
        r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
        return r.stdout

    lines: list[str] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as ex:
        for out in ex.map(one, files):
            if out:
                lines.extend(out.splitlines())

    diags = collect_unique(lines)
    counts = Counter(d[4] for d in diags)
    mode = "full" if full_profile else "curated"
    print(f"== clang-tidy ({mode}, {len(files)} TUs, {time.time() - t0:.1f}s): {len(diags)} unique diagnostics ==")
    for chk, n in counts.most_common():
        print(f"  {n:4d}  {chk}")
    for fn, ln, sev, msg, chk in diags[:80]:
        print(f"  {fn}:{ln}: {sev}: {msg} [{chk}]")
    if len(diags) > 80:
        print(f"  ... ({len(diags) - 80} more omitted)")
    return 1 if diags else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--changed", metavar="BASE", help="Check only .cpp files changed vs BASE (runs curated clang++ + clang-tidy)")
    ap.add_argument("--files", nargs="+", help="Check specific .cpp file(s)")
    ap.add_argument("--tidy", action="store_true", help="Run curated clang-tidy (harness/static-check.clang-tidy)")
    ap.add_argument("--tidy-full", action="store_true", help="Run full bugprone/performance/clang-analyzer clang-tidy profile")
    ap.add_argument("--gcc", action="store_true", help="Run g++ check")
    ap.add_argument("--cppcheck", action="store_true", help="Run cppcheck")
    ap.add_argument("--full", action="store_true", help="Run full 4-tool audit (clang++, g++, cppcheck, full clang-tidy)")
    ap.add_argument("--audit-warnings", action="store_true", help="Use unfiltered -Wall -Wextra + extra flags instead of zero-flood curated flags")
    ap.add_argument("-j", "--jobs", type=int, default=default_workers(), help="Parallel worker count")
    args = ap.parse_args()

    all_files = all_game_files()
    ensure_generated_and_compdb(all_files)

    if args.files:
        targets = [Path(f).resolve() for f in args.files]
    elif args.changed:
        targets = changed_game_files(args.changed)
    else:
        targets = all_files

    if not targets:
        print("No matching Game/Source/WipeoutBuggy/*.cpp files to check.")
        return 0

    audit = args.full or args.audit_warnings
    rc = 0
    rc |= run_compiler("clang++", CLANG_AUDIT_FLAGS if audit else CLANG_CURATED_FLAGS, targets, args.jobs)
    if args.gcc or args.full:
        rc |= run_compiler("g++", GCC_AUDIT_FLAGS if audit else GCC_CURATED_FLAGS, targets, args.jobs)
    if args.cppcheck or args.full:
        rc |= run_cppcheck(targets, args.jobs)
    if args.tidy or args.tidy_full or args.full or args.changed:
        rc |= run_clang_tidy(targets, args.jobs, full_profile=(args.tidy_full or args.full))

    return 0 if args.full else rc


if __name__ == "__main__":
    raise SystemExit(main())
