"""Read -SeatMasks output next to a 16:9 -RoundVideo film (NumPy, Pillow for --pictures).

    python Game/Tools/seat_masks.py drive.masks --fps 30 --pictures

The renderer supplies the frontmost opaque/masked surface. Assign crowd
pixels to the closest projected body in 3D, including fallen riders in the
competition. This is an estimate of individuals, especially during tumbles.
No weapon, terrain or tower pixels count towards a body. Translucency and
the HUD are outside the depth buffer. Always compare pictures with the film.
"""
import argparse
import csv
from pathlib import Path

import numpy as np


def measure(path, pictures=False):
    lines = path.with_suffix(".csv").read_text().splitlines()
    fov, width, height, wave, boost, kills = map(float, lines[0].split(","))
    width, height = int(width), int(height)
    mask = np.fromfile(path, dtype="<u2").reshape(height, width)
    scale = width / (2 * np.tan(np.deg2rad(fov / 2)))
    crowd = (mask > 0) & (mask < 60000)
    y, x = np.nonzero(crowd)
    depth = mask[y, x].astype(float)
    points = np.column_stack((depth, depth * (x + .5 - width / 2) / scale,
                              depth * (height / 2 - y - .5) / scale))
    # The camera looks along X. Feet and head are in its local frame in cm.
    # Limit each search to a screen rectangle and depth slab, then use
    # distance to the actual upright axis. Never count a pixel twice.
    bodies = np.array([list(map(float, row.split(","))) for row in lines[1:]]).reshape(-1, 9)
    owner = np.full(len(x), -1, dtype=int)
    best = np.full(len(x), np.inf)
    for i, row in enumerate(bodies):
        foot, head = row[1:4], row[4:7]
        centre = (foot + head) * .5
        if centre[0] < 1:
            continue
        u, v = centre[1:] * scale / centre[0]
        radius = scale * 320 / max(centre[0] - 180, 1)
        if abs(u) > width / 2 + radius or abs(v) > height / 2 + radius:
            continue
        idx = np.flatnonzero((abs(x + .5 - width / 2 - u) < radius) &
                             (abs(height / 2 - y - .5 - v) < radius) &
                             (abs(depth - centre[0]) < 240))
        if not len(idx):
            continue
        axis = head - foot
        delta = points[idx] - foot
        t = np.clip((delta @ axis) / max(axis @ axis, 1), 0, 1)
        dist = np.sum((delta - t[:, None] * axis) ** 2, axis=1)
        take = (dist < best[idx]) & (dist < 120 ** 2)
        best[idx[take]] = dist[take]
        owner[idx[take]] = i

    counts = np.bincount(owner + 1, minlength=len(bodies) + 1)[1:]
    low = np.full(len(bodies) + 1, height)
    high = np.full(len(bodies) + 1, -1)
    np.minimum.at(low, owner + 1, y)
    np.maximum.at(high, owner + 1, y)
    span = (high[1:] - low[1:] + 1) / height
    alive = bodies[:, 7] > 0
    visible = alive & (span >= .03) & (counts >= 24)
    big = visible & (span >= .06) & (counts >= 96)
    # A pack down at a rear wheel and one across the road can cover
    # equal areas. Also report whose visible centre is ahead of the hood
    # for the high chase camera. This screen region is not a collision test.
    cx = np.bincount(owner + 1, weights=x + .5, minlength=len(bodies) + 1)[1:]
    cy = np.bincount(owner + 1, weights=y + .5, minlength=len(bodies) + 1)[1:]
    road = ((cx >= .25 * width * counts) & (cx < .75 * width * counts) &
            (cy < .56 * height * counts))
    seen = np.r_[False, visible][owner + 1]
    if pictures:
        from PIL import Image

        rgb = np.zeros((*mask.shape, 3), dtype=np.uint8)
        rgb[mask == 60002] = (55, 58, 82)
        rgb[mask == 60001] = (202, 132, 255)
        rgb[mask == 60000] = (255, 100, 36)
        rgb[crowd] = (105, 108, 106)
        rgb[y[seen], x[seen]] = (60, 255, 174)
        prominent = np.r_[False, big][owner + 1]
        rgb[y[prominent], x[prominent]] = (255, 242, 45)
        Image.fromarray(rgb).save(path.with_suffix(".png"))
    pct = 100 / mask.size
    return dict(frame=int(path.stem), wave=int(wave), boosting=int(boost), kills=int(kills),
                visible=int(visible.sum()), large=int(big.sum()),
                road_visible=int((road & visible).sum()), road_large=int((road & big).sum()),
                riding=int((visible & (bodies[:, 8] > 0)).sum()),
                road_riding=int((road & visible & (bodies[:, 8] > 0)).sum()),
                bodies_pct=round(seen.sum() * pct, 4),
                all_crowd_pct=round(crowd.sum() * pct, 4),
                weapons_pct=round((mask == 60000).sum() * pct, 4),
                effects_pct=round((mask == 60001).sum() * pct, 4),
                towers_pct=round((mask == 60002).sum() * pct, 4))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--pictures", action="store_true")
    parser.add_argument("--fps", type=float, default=30)
    args = parser.parse_args()
    paths = sorted(args.directory.glob("*.bin"))
    if not paths or args.fps <= 0:
        parser.error("Need .bin samples and a positive film rate")
    rows = [measure(path, args.pictures) for path in paths]
    if any(b["frame"] - a["frame"] != 15 for a, b in zip(rows, rows[1:])):
        parser.error("Missing samples, check the capture log")
    with (args.directory / "summary.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    run = longest = 0
    for row in rows:
        run = 0 if row["visible"] else run + 1
        longest = max(longest, run)
    print(f"{len(rows)} frames, longest empty stretch ~{longest * 15 / args.fps:.1f}s")
    for key in ("visible", "large", "road_visible", "road_large", "riding", "road_riding", "bodies_pct", "all_crowd_pct",
                "weapons_pct", "effects_pct", "towers_pct"):
        v = np.array([r[key] for r in rows])
        print(f"{key:16} mean {v.mean():6.3f} median {np.median(v):6.3f} "
              f"p90 {np.percentile(v, 90):6.3f} peak {v.max():6.3f} at "
              f"{rows[v.argmax()]['frame'] / args.fps:.1f}s")


if __name__ == "__main__":
    main()
