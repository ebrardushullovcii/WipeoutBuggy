#!/usr/bin/env python3
"""A film of an online race from above, out of what online_races.py left in its folder: the same moment as two players see it, side by side.

  python3 harness/online_film.py <folder with 0, 1, ...> film.mp4 [from=30] [for=15]

The thin outlines are where the cars really are at that moment. Without from it shows where the two drive closest together."""
import subprocess, sys, pathlib
import numpy as np
from PIL import Image, ImageDraw
from online_races import load, at, T, ID, X, Y, QX, QW, AWAY, S, U, CLOCK, FLAGS
from draw import font

W, H, SCALE, FPS = 640, 720, 26, 30  # pixels for each metre
COLORS = ["#f7b32b", "#2ec4b6", "#9b5de5", "#ff6b6b", "#8ecae6", "#b5e48c", "#f4a261", "#e5989b"]


def heading(q):
    x, y, z, w = q.T
    return np.arctan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))


def road(games):
    """The middle of the road, its direction to the right and how far it goes to both sides, from where everybody drove."""
    a = np.concatenate([r for g in games for r in g.values()]); a = a[a[:, CLOCK] > 0]
    out = []
    for s in np.arange(a[:, S].min(), a[:, S].max(), 4):
        b = a[np.abs(a[:, S] - s) < 4]
        if len(b) < 20 or np.ptp(b[:, U]) < 1: continue
        fit, *_ = np.linalg.lstsq(np.stack([np.ones(len(b)), b[:, U], b[:, S] - s], axis=1), b[:, [X, Y]], rcond=None)
        if 60 < np.linalg.norm(fit[1]) < 160: out.append((*fit[0], *fit[1], min(b[:, U].min() - 2, -8), max(b[:, U].max() + 2, 8)))
    return np.array(out)


def main():
    folder, film = pathlib.Path(sys.argv[1]), sys.argv[2]
    wish = dict(a.split("=") for a in sys.argv[3:])
    games = load(folder)[:2]
    me = [max(i for i, r in g.items() if not r[len(r) // 2, AWAY]) for g in games]  # people come after the Tank Chasers
    truth = {}
    for g in load(folder):
        for i, r in g.items():
            if not r[len(r) // 2, AWAY]: truth[i] = r
    a, b = (truth[i] for i in me)
    home = min(r[(r[:, FLAGS].astype(int) & 8) > 0][:, T].min(initial=r[-1, T]) for r in (a, b))
    times = np.arange(a[np.searchsorted(a[:, CLOCK], 5), T], home - 2, 0.1)
    length = float(wish.get("for", 15)); wide = int(length * 10)
    gap = np.minimum(np.linalg.norm(at(a, times, [X, Y]) - at(b, times, [X, Y]), axis=1), 3000)
    begin = a[np.searchsorted(a[:, CLOCK], float(wish["from"])), T] if "from" in wish else times[np.convolve(gap, np.ones(wide), "valid").argmin()]
    way = road(games)
    pipe = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W * 2 + 8}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", film], stdin=subprocess.PIPE)
    big, small = font(26), font(18)
    for n in range(int(length * FPS)):
        t = begin + n / FPS
        both = Image.new("RGB", (W * 2 + 8, H), "#14212b")
        # Both pictures stand on the same spot, so they can be compared.
        mid = (at(a, [t], [X, Y])[0] + at(b, [t], [X, Y])[0]) / 2
        near = way[np.linalg.norm(way[:, :2] - mid, axis=1).argmin()]
        up = np.array([near[3], -near[2]]) / np.linalg.norm(near[2:4]); ahead = at(a, [t + 0.5], [X, Y])[0] - at(a, [t - 0.5], [X, Y])[0]
        if up @ ahead < 0: up = -up
        right = np.array([-up[1], up[0]])  # the world's Y goes to the right of X
        place = lambda p: np.stack([(p - mid) @ right * SCALE / 100 + W / 2, H * 0.55 - (p - mid) @ up * SCALE / 100], axis=-1)
        for g, game in enumerate(games):
            p = Image.new("RGB", (W, H), "#6a994e"); d = ImageDraw.Draw(p)
            for i in range(len(way) - 1):
                if np.linalg.norm(way[i, :2] - mid) > 6000 or np.linalg.norm(way[i, :2] - way[i + 1, :2]) > 1500: continue
                q = np.stack([way[i, :2] + way[i, 2:4] * way[i, 4], way[i, :2] + way[i, 2:4] * way[i, 5], way[i + 1, :2] + way[i + 1, 2:4] * way[i + 1, 5], way[i + 1, :2] + way[i + 1, 2:4] * way[i + 1, 4]])
                d.polygon([tuple(v) for v in place(q)], fill="#e0b27a" if i % 2 else "#dbab70")
            def box(rows, **how):
                if not rows[0, T] <= t <= rows[-1, T]: return None
                k = np.searchsorted(rows[:, T], t).clip(0, len(rows) - 1); c = at(rows, [t], [X, Y])[0]; h = heading(rows[k:k + 1, QX:QW + 1])[0]
                f, s = np.array([np.cos(h), np.sin(h)]), np.array([-np.sin(h), np.cos(h)])
                q = place(np.stack([c + f * 200 + s * 95, c + f * 200 - s * 95, c - f * 200 - s * 95, c - f * 200 + s * 95]))
                d.polygon([tuple(v) for v in q], **how); return place(c), q
            for i, rows in game.items():
                got = box(rows, fill=COLORS[me.index(i)] if i in me else "#5c6b73", outline="#14212b", width=3)
                if got: d.line([tuple(got[1][0]), tuple(got[1][1])], fill="#14212b", width=6)
                if got and i in me: d.text((got[0][0], got[0][1] + (62 if me.index(i) else -62)), f"Player {me.index(i) + 1}", font=small, fill="white", anchor="mm", stroke_width=3, stroke_fill="#14212b")
            for i, rows in truth.items(): box(rows, outline="white", width=1)
            d.rectangle((0, 0, W, 46), fill="#14212b"); d.text((W / 2, 23), f"On player {g + 1}'s screen", font=big, fill="white", anchor="mm")
            both.paste(p, (g * (W + 8), 0))
        pipe.stdin.write(both.tobytes())
    pipe.stdin.close(); pipe.wait()


if __name__ == "__main__": main()
