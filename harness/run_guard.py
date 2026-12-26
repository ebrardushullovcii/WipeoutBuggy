"""Fingerprinting and anti-mixing guards for harness/mixes.py and harness/count.py.

Reuses harness.py's cache hashing helpers so every input that can change a round
(git commit, play binary, map .bin/.json, effective CSV tables/--data/rule edits,
Game/Config/Default*.ini, harness/art/*.json, Game/Content/Data/*.json,
HARNESS_FPS/FRAMES/SWITCHES/CHECKSUM, MIX_STEPS, MIX_CROWD, MIX_PAIRS, MIX_MAPS, MIX_HAS,
and --garage) is captured in one fingerprint stored on the folder and on every row.
"""
import hashlib, json, os, shutil, subprocess, time
from pathlib import Path

import scenario


def git_commit(repo):
    """Returns HEAD commit SHA when repo is a git checkout, else empty string."""
    if not (Path(repo) / ".git").exists():
        return ""
    try:
        r = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True, timeout=5)
        return r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def _dir_digest(directory, pattern, h):
    d = hashlib.sha256()
    p = Path(directory)
    if p.is_dir():
        for f in sorted(p.glob(pattern)):
            if f.is_file():
                d.update(f"\0{f.name}\0".encode())
                d.update(h._file_digest(f))
    return d.hexdigest()[:16]


def _tree_digest(directory, h):
    d = hashlib.sha256()
    root = Path(directory)
    if root.is_dir():
        skip = {".git", "__pycache__", "node_modules"}
        files = []
        for base, dirs, names in os.walk(root):
            dirs[:] = sorted(x for x in dirs if x not in skip)
            for name in sorted(names):
                files.append(Path(base) / name)
        for f in files:
            rel = f.relative_to(root).as_posix()
            d.update(f"\0{rel}\0".encode())
            d.update(h._file_digest(f))
    return d.hexdigest()[:16]


def tables_digest(tables, data_dir, repo, h):
    """Canonical digest of all effective CSV tables (base data/ + --data + in-memory edits)."""
    base_dir = Path(repo) / "data"
    alt_dir = Path(data_dir) if data_dir else None
    overrides = tables.files() if tables is not None else {}
    names = set(overrides)
    if base_dir.is_dir():
        names.update(f.name for f in base_dir.glob("*.csv") if f.is_file())
    if alt_dir and alt_dir.is_dir():
        names.update(f.name for f in alt_dir.glob("*.csv") if f.is_file())
    d = hashlib.sha256()
    for name in sorted(names):
        d.update(f"\0{name}\0".encode())
        if name in overrides:
            d.update(hashlib.sha256(overrides[name].encode("utf-8")).digest())
        elif alt_dir and (alt_dir / name).is_file():
            d.update(h._file_digest(alt_dir / name))
        elif (base_dir / name).is_file():
            d.update(h._file_digest(base_dir / name))
    return d.hexdigest()[:16]


def _map_dir_for(h, env):
    for p in (env.get("HARNESS_MAPS"), h.HERE / "maps"):
        if p and Path(p).exists():
            return Path(p)
    return None


def _hash_parts(parts):
    raw = json.dumps(parts, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]


def exact_fingerprint(h, tables, *, maps, steps, crowd, garage=0, data_dir=None, env=None):
    """Fingerprint of everything that can change an exact C++ harness mix/count round."""
    e = os.environ if env is None else env
    play_bin = h.BUILD / "play"
    md = _map_dir_for(h, e)
    map_hashes = {}
    for m in sorted(set(maps)):
        entry = {}
        for ext in ("bin", "json"):
            f = (md / f"{m}.{ext}") if md is not None else None
            entry[ext] = h._file_digest(f).hex()[:16] if (f is not None and f.is_file()) else "missing"
        map_hashes[m] = entry
    parts = {
        "commit": git_commit(h.REPO) or "none",
        "binary": h._file_digest(play_bin).hex()[:16] if play_bin.is_file() else "missing",
        "env": {var: e.get(var, "") for var in h.CACHE_ENV},
        "mix": {
            "steps": int(steps),
            "crowd": float(crowd),
            "garage": int(garage),
            "maps": list(maps),
            "has": e.get("MIX_HAS", ""),
            "reroll": e.get("MIX_REROLL", "0") == "1",
            "pairs": e.get("MIX_PAIRS", "0") == "1",
        },
        "tables": tables_digest(tables, data_dir, h.REPO, h),
        "config": _dir_digest(h.REPO / "Game" / "Config", "Default*.ini", h),
        "content_data": _dir_digest(h.REPO / "Game" / "Content" / "Data", "*.json", h),
        "art": _dir_digest(h.HERE / "art", "*.json", h),
        "maps": map_hashes,
    }
    return _hash_parts(parts), parts


def stage_fingerprint(h, tables, data_dir=None):
    """Fingerprint of everything copied into mixes' rough stage/ folder."""
    rough_mjs = h.HERE / "rough.mjs"
    tuning = h.REPO / "Game" / "Source" / "WipeoutBuggy" / "BuggyTuning.h"
    parts = {
        "commit": git_commit(h.REPO) or "none",
        "tables": tables_digest(tables, data_dir, h.REPO, h),
        "sim": _tree_digest(h.REPO / "sim", h),
        "rough_mjs": h._file_digest(rough_mjs).hex()[:16] if rough_mjs.is_file() else "missing",
        "tuning": h._file_digest(tuning).hex()[:16] if tuning.is_file() else "missing",
        "config": _dir_digest(h.REPO / "Game" / "Config", "Default*.ini", h),
    }
    return _hash_parts(parts), parts


def rough_fingerprint(h, tables, *, maps, crowd, data_dir=None, env=None):
    """Fingerprint of everything that can change a rough (Node) mix round."""
    e = os.environ if env is None else env
    _, base = stage_fingerprint(h, tables, data_dir)
    parts = {
        **base,
        "mix": {
            "crowd": float(crowd),
            "maps": list(maps),
            "has": e.get("MIX_HAS", ""),
        },
    }
    return _hash_parts(parts), parts


def diff_parts(old_parts, new_parts):
    """Lists top-level (and one-level nested) component names whose digests differ."""
    if not isinstance(old_parts, dict) or not isinstance(new_parts, dict):
        return []
    changed = []
    for k in sorted(set(old_parts) | set(new_parts)):
        a, b = old_parts.get(k), new_parts.get(k)
        if a == b:
            continue
        if isinstance(a, dict) and isinstance(b, dict):
            for sub in sorted(set(a) | set(b)):
                if a.get(sub) != b.get(sub):
                    changed.append(f"{k}.{sub}")
        else:
            changed.append(k)
    return changed


def scan_jsonl(folder, stem):
    """Reads existing non-empty rows from <stem>*.jsonl in folder and returns (files, row_count, fps_set)."""
    files = sorted(p for p in Path(folder).glob(f"{stem}*.jsonl") if p.is_file())
    count, fps = 0, set()
    for p in files:
        with p.open(encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                row = json.loads(line)
                count += 1
                fps.add(row.get("fingerprint"))
    return files, count, fps


def _archive_files(folder, paths, old_tag):
    arch = Path(folder) / "archive"
    arch.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    moved = []
    for p in paths:
        if not p.exists():
            continue
        stem = p.name
        dest = arch / f"{old_tag}-{stamp}-{stem}"
        n = 1
        while dest.exists():
            dest = arch / f"{old_tag}-{stamp}-{n}-{stem}"
            n += 1
        shutil.move(str(p), str(dest))
        moved.append(dest)
    return moved


def guard_jsonl(folder, stem, fp, parts, fresh=False):
    """Verifies existing <stem>*.jsonl matches fp; stops on mismatch unless fresh=True archives old files aside."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    meta = folder / f"{stem}.fingerprint.json"
    saved = None
    if meta.is_file():
        try:
            saved = json.loads(meta.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            saved = None
    saved_fp = saved.get("fingerprint") if isinstance(saved, dict) else None

    files, count, row_fps = scan_jsonl(folder, stem)
    if count == 0:
        if files and fresh:
            _archive_files(folder, [*files, meta], saved_fp or "empty")
        meta.write_text(json.dumps({"fingerprint": fp, "parts": parts}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return {"resumed": 0, "archived": []}

    matches = (row_fps == {fp}) and (saved_fp in (None, fp))
    if matches:
        if saved_fp != fp:
            meta.write_text(json.dumps({"fingerprint": fp, "parts": parts}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return {"resumed": count, "archived": []}

    old_fps = sorted(x or "<none>" for x in row_fps)
    if saved_fp and saved_fp not in row_fps:
        old_fps.append(f"meta:{saved_fp}")
    old_desc = ", ".join(old_fps)
    diffs = diff_parts(saved.get("parts") if isinstance(saved, dict) else None, parts)
    diff_note = f" (changed: {', '.join(diffs)})" if diffs else ""
    if not fresh:
        raise scenario.Wrong(
            f"refusing to mix {folder / (stem + '.jsonl')}: existing {count} rounds have fingerprint {old_desc} "
            f"but current build/settings have {fp}{diff_note}. Pass --fresh to move the old file aside and start fresh."
        )
    old_tag = saved_fp or next((x for x in row_fps if x), None) or "legacy"
    moved = _archive_files(folder, [*files, meta], old_tag)
    meta.write_text(json.dumps({"fingerprint": fp, "parts": parts}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {"resumed": 0, "archived": moved}


def describe_start(folder, stem, fp, parts, fresh=False):
    """One-line human summary for count.py startup printing."""
    commit = (parts.get("commit") or "none")[:10]
    binary = (parts.get("binary") or "missing")[:10]
    _, count, row_fps = scan_jsonl(folder, stem)
    target = Path(folder) / f"{stem}.jsonl"
    if count == 0:
        state = f"starting fresh in {target}"
    elif row_fps == {fp}:
        state = f"resuming {count} matching rounds in {target}"
    elif fresh:
        old_desc = ", ".join(sorted(x or "<none>" for x in row_fps))
        state = f"--fresh will move aside {count} old rounds ({old_desc}) in {target}"
    else:
        old_desc = ", ".join(sorted(x or "<none>" for x in row_fps))
        state = f"MISMATCH in {target}: {count} existing rounds have {old_desc}"
    return f"fingerprint {fp} (commit {commit}, binary {binary}): {state}"


def verify_jsonl_fingerprint(path, expected_fp=None):
    """Fails if path contains missing, mixed, or unexpected fingerprints. Returns (count, fp)."""
    p = Path(path)
    count, fps = 0, set()
    with p.open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            count += 1
            fps.add(row.get("fingerprint"))
    if count == 0:
        raise scenario.Wrong(f"{p}: contains no rounds")
    if None in fps or "" in fps:
        raise scenario.Wrong(f"{p}: contains rounds without a fingerprint (mixed or legacy file)")
    if len(fps) > 1:
        raise scenario.Wrong(f"{p}: contains mixed fingerprints: {', '.join(sorted(fps))}")
    got = next(iter(fps))
    if expected_fp is not None and got != expected_fp:
        raise scenario.Wrong(f"{p}: fingerprint {got} does not match expected {expected_fp}")
    return count, got
