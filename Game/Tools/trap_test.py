"""Queue real, windowless buggy drives. Run from a built project with imported levels."""
import argparse
import csv
import math
import os
from collections import Counter, defaultdict
from pathlib import Path
import subprocess
import sys
import time

GAME = Path(__file__).resolve().parents[1]
MAPS = "Coast Redwater Dam Ship Corn Airport Ski Moon".split()
TRACKS = "SaltRush PipeDream DownTheDrain AbandonShip ShortCut FinalBoardingCall BlackRun".split()
OUTCOMES = ("free", "first", "second", "failed", "out")
POSE = ("x", "y", "z", "pitch", "yaw", "roll")
TURN = "D:/UnrealSetup/turn.sh"


def read_attempts(folder):
    sites, completed, skipped, lost, trapped = map(int, (folder / "counts.txt").read_text().split())
    with (folder / "attempts.tsv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    counts = Counter(row["result"] for row in rows)
    if (completed != len(rows) or completed + skipped != 3 * sites or skipped < 0 or
            completed <= lost or counts["out"] != lost or set(counts) - set(OUTCOMES) or
            trapped != sum(counts[k] for k in ("first", "second", "failed"))):
        raise ValueError("incomplete sweep or inconsistent counts")
    seen = set()
    for row in rows:
        key = int(row["site"]), int(row["angle"])
        if key in seen or not (0 <= key[0] < sites and 0 <= key[1] < 3):
            raise ValueError(f"duplicate or invalid trial {key}")
        seen.add(key)
        if not all(math.isfinite(float(row[k])) for k in (*POSE, "first_m", "second_m")):
            raise ValueError("invalid car pose or reset distance")
    return rows, (f"{completed - lost} drives, {skipped} blocked starts, {lost} water or out, "
                  f"{trapped} stuck, {counts['failed']} still stuck after two resets")


def distance(a, b):
    return math.dist([float(a[k]) for k in POSE[:3]], [float(b[k]) for k in POSE[:3]])


def places(rows):
    # Nearby sweeps can hit the same corner. Use actual resting poses, preserving separate decks.
    # Denominator = all valid approaches to the contributing sample sites, each counted once.
    by_site = Counter(row["site"] for row in rows if row["result"] != "out")
    groups = []
    for row in sorted(rows, key=lambda r: (-OUTCOMES.index(r["result"]), int(r["site"]), int(r["angle"]))):
        if row["result"] in ("free", "out"):
            continue
        group = next((g for g in groups if distance(row, g[0]) < 3), None)
        if group is None:
            groups.append([row])
        else:
            group.append(row)
    result = []
    for group in groups:
        count = Counter(row["result"] for row in group)
        tries = sum(by_site[site] for site in {row["site"] for row in group})
        labels = sorted({label for row in group for label in row["touched"].split(" + ") if label})
        result.append(dict(group[0], touched=" + ".join(labels) or "no hit reported",
                           tries=tries, stuck=len(group), first=count["first"],
                           second=count["second"], failed=count["failed"]))
    return sorted(result, key=severity, reverse=True)


def severity(row):
    return row["failed"], row["second"], row["stuck"] / row["tries"], row["stuck"]


def report(folder):
    rows, summary = read_attempts(folder)
    ranked = places(rows)
    columns = ("x", "y", "z", "touched", "stuck", "tries", "first", "second", "failed", "first_m", "second_m", "site", "angle")
    with (folder / "places.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(ranked)
    with (folder / "photos.txt").open("w", encoding="ascii") as stream:
        for row in ranked[:10]:
            print(*(row[key] for key in POSE), file=stream)
    return summary, [(folder, i, row) for i, row in enumerate(ranked[:10], 1)]


def sheet(path, selected):
    from PIL import Image, ImageDraw, ImageFont
    image = Image.new("RGB", (1296, 444 * ((len(selected) + 1) // 2)), "#101922")
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype("segoeui.ttf", 19)
    bold = ImageFont.truetype("segoeuib.ttf", 21)
    for n, (folder, i, row) in enumerate(selected):
        x, y = n % 2 * 648 + 4, n // 2 * 444 + 4
        with Image.open(folder / f"place-{i:02}.png") as shot:
            image.paste(shot.resize((640, 360)), (x, y))
        title = f"{n + 1}. {folder.name}   ({float(row['x']):.1f}, {float(row['y']):.1f})   height {float(row['z']):.1f} m"
        draw.text((x+8, y+364), title, font=bold, fill="#ffffff")
        resets = f"stuck {row['stuck']}/{row['tries']}     free after first {row['first']}     second {row['second']}     still stuck {row['failed']}"
        draw.text((x+8, y+390), resets, font=font, fill="#ffbd68" if row["failed"] else "#80e2cd")
        draw.text((x+8, y+413), row["touched"][:48], font=font, fill="#ced9e7")
    image.save(path)


def worker(level, tag, mode, switches=()):
    # This process runs inside the queue ticket. The watchdog excludes queue time.
    folder = GAME / "Saved" / "TrapTests" / tag / level
    engine = Path(os.environ.get("UE_ROOT") or "D:/Epic Games/UE_5.9")
    exe = engine / "Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
    flags = ["-nullrhi"] if mode == "drive" else [
        "-TrapPhotos", "-RenderOffscreen", "-windowed", "-ResX=1280", "-ResY=720"]
    command = [str(exe), str(GAME / "WipeoutBuggy.uproject"), f"/Game/Maps/{level}", "-game",
               "-SkipCompile", "-unattended", "-nosplash", "-nosound", "-benchmark",
               "-UseFixedTimeStep", "-FPS=60", f"-TrapTest={tag}",
               f"-ProfileDir={folder / 'profile'}", f"-abslog={folder / (mode + '.log')}", *flags,
               *("-" + name for name in switches)]
    with (folder / f"{mode}.out").open("w") as out:
        return subprocess.run(command, cwd=GAME, stdout=out, stderr=subprocess.STDOUT,
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),  # the flag only exists on Windows
                              timeout=360 if mode == "drive" else 150).returncode


def queue(level, tag, mode, switches=()):
    bash = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Git/bin/bash.exe"
    subprocess.run([str(bash), TURN, "unreal", "4000", Path(sys.executable).as_posix(),
                    Path(__file__).resolve().as_posix(), *(f"--switch={name}" for name in switches),
                    "--worker", level, tag, mode],
                   cwd=GAME.parent, check=True)


def run(levels, switches=()):
    tag = str(time.time_ns())
    root = GAME / "Saved" / "TrapTests" / tag
    root.mkdir(parents=True)
    print(f"Reports in {root}", flush=True)
    summaries, photos = [], []
    if switches:
        # A sweep with something switched off is a comparison, and its list must never be taken for the game as it is.
        summaries.append("Switches: " + " ".join("-" + name for name in switches))
        print(summaries[-1], flush=True)
    failed = False
    for level in levels:
        folder = root / level
        folder.mkdir()
        try:
            print(f"Driving {level}", flush=True)
            queue(level, tag, "drive", switches)
            summary, selected = report(folder)
            failed |= bool(selected)
            summaries.append(f"{level}   {summary}")
            if selected:
                photos.append((level, selected))
        except (OSError, ValueError, KeyError, TypeError, csv.Error, subprocess.SubprocessError) as exc:
            summaries.append(f"{level}   incomplete sweep ({exc})")
            failed = True
        print(summaries[-1], flush=True)
    for level, selected in photos:
        try:
            queue(level, tag, "photos", switches)
            sheet(root / level / "worst.png", selected)
        except (OSError, ValueError, ImportError, subprocess.SubprocessError) as exc:
            summaries.append(f"{level}   missing pictures ({exc})")
            failed = True
    if photos:
        best = sorted((p for _, group in photos for p in group), key=lambda p: severity(p[2]), reverse=True)
        try:
            sheet(root / "worst.png", best[:10])
        except (OSError, ValueError, ImportError) as exc:
            summaries.append(f"Combined picture missing ({exc})")
            failed = True
    summaries.append("FAILED" if failed else "PASSED")
    (root / "summary.txt").write_text("\n".join(summaries) + "\n", encoding="utf-8")
    print("\n".join(summaries))
    return int(failed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", nargs=3, help=argparse.SUPPRESS)
    parser.add_argument("--level", choices=MAPS + TRACKS, help="only run this level")
    parser.add_argument("--switch", action="append", default=[], metavar="NAME",
                        help="an extra switch for the game, without its dash, for a comparison: --switch NoTownGuards")
    args = parser.parse_args()
    switches = [name.lstrip("-") for name in args.switch]
    if args.worker:
        sys.exit(worker(*args.worker, switches))
    sys.exit(run([args.level] if args.level else MAPS + TRACKS, switches))
