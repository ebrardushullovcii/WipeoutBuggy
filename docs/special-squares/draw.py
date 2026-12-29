"""Draws docs/special-squares/maps.svg from the tables: the ground, the roads, the tank and every special square.
python3 docs/special-squares/draw.py   after a change to the column Kind of data/map_sites.csv"""
import array, csv, gzip, math, struct
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
table = lambda n: list(csv.DictReader(open(REPO / "data" / f"{n}.csv", encoding="utf-8-sig")))
COLOR = {"Crowds": "#2f8fe0", "Strong": "#e5402f", "Slow": "#17a7b8", "Flyers": "#4caf50", "Far": "#8d6be8", "Xp": "#f25cb4"}
ROAD = ["#ffd23f", "#ff8a5c", "#7ed0ff", "#b7e07a"]
W, H, PAD = 560, 470, 26


def sign(kind, x, y, r=15):
    s, k = [f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{COLOR[kind]}" stroke="#14203a" stroke-width="2.5"/>'], r / 20
    path = lambda d, fill="none", w=3: s.append(f'<path transform="translate({x:.1f} {y:.1f}) scale({k})" d="{d}" fill="{fill}" stroke="#fff6e0" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
    if kind == "Crowds": [path(f"M{a} -8a4 4 0 1 0 .1 0M{a-4} 8v-3a4 4 0 0 1 8 0v3z", "#fff6e0", 1) for a in (-8, 8, 0)]
    if kind == "Strong": path("M-11 8L-13 -8L-5 0L0 -12L5 0L13 -8L11 8Z", "#fff6e0", 1)
    if kind == "Slow": path("M0 -13V13M-11 -6.5L11 6.5M-11 6.5L11 -6.5")
    if kind == "Flyers": path("M-12 9Q-10 -8 13 -12Q12 -6 6 -4Q9 -2 2 2Q4 4 -3 6Q-8 10 -12 9Z", "#fff6e0", 1)
    if kind == "Far": path("M8 0a8 8 0 1 0 -16 0a8 8 0 1 0 16 0M0 -14V-5M0 14V5M-14 0H-5M14 0H5")
    if kind == "Xp": path("M0 -13L3.8 -4.6L13 -4L6 2.2L8 11L0 6.3L-8 11L-6 2.2L-13 -4L-3.8 -4.6Z", "#ffcf33", 1)
    return "".join(s)


def one(m, x0, y0):
    b = gzip.open(REPO / "data" / f"ground-{m['Name'].lower()}.bin.gz").read()
    w, h, cell, gx, gy = struct.unpack("<5i", b[8:28])
    solid, z = b[32 + w * h * 2: 32 + w * h * 3], array.array("h"); z.frombytes(b[32: 32 + w * h * 2])
    water = struct.unpack("<i", b[36 + w * h * 3: 40 + w * h * 3])[0]
    roads = {}
    for p in table("map_road_points"):
        if p["Map"] == m["Name"]: roads.setdefault(int(p["Road"]), []).append((int(p["Point"]), float(p["X"]), float(p["Y"])))
    sites = [s for s in table("map_sites") if s["Map"] == m["Name"]]
    xs = [p[1] for r in roads.values() for p in r] + [float(s["X"]) for s in sites]; ys = [p[2] for r in roads.values() for p in r] + [float(s["Y"]) for s in sites]
    scale = min((W - 2 * PAD) / (max(xs) - min(xs)), (H - 2 * PAD - 30) / (max(ys) - min(ys)))
    mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    at = lambda x, y: (x0 + W / 2 + (x - mx) * scale, y0 + 30 + (H - 30) / 2 - (y - my) * scale)
    out = [f'<clipPath id="{m["Name"]}"><rect x="{x0}" y="{y0+30}" width="{W}" height="{H-30}" rx="14"/></clipPath><g clip-path="url(#{m["Name"]})"><rect x="{x0}" y="{y0+30}" width="{W}" height="{H-30}" fill="#7fb6c9"/>']
    step = 6
    for j in range(0, h - step, step):
        run = None
        for i in range(0, w + step, step):
            k = (j + step // 2) * w + i + step // 2
            dry = i < w - step and z[k] > water
            if dry and run is None: run = i
            if not dry and run is not None:
                a, c = at((gx + run * cell) / 100, (gy + (j + step) * cell) / 100), at((gx + i * cell) / 100, (gy + j * cell) / 100); run = None
                if a[0] < x0 + W and c[0] > x0 and a[1] < y0 + H and c[1] > y0: out.append(f'<path d="M{a[0]:.0f} {a[1]:.1f}H{c[0]:.0f}V{c[1]+.5:.1f}H{a[0]:.0f}z" fill="#e4dcc0"/>')
    for r, points in sorted(roads.items()):
        line = " ".join("%.0f,%.0f" % at(*p[1:]) for p in sorted(points))
        out.append(f'<polyline points="{line}" fill="none" stroke="#14203a" stroke-width="10" stroke-linejoin="round"/><polyline points="{line}" fill="none" stroke="{ROAD[r-1]}" stroke-width="6" stroke-linejoin="round"/>')
    for s in sites:
        if not s["Kind"]: a = at(float(s["X"]), float(s["Y"])); out.append(f'<circle cx="{a[0]:.0f}" cy="{a[1]:.0f}" r="2.5" fill="#8c8a7c"/>')
    t = at(float(m["TankX"]), float(m["TankY"])); out.append(f'<circle cx="{t[0]:.0f}" cy="{t[1]:.0f}" r="13" fill="#fff6e0" stroke="#14203a" stroke-width="3"/><text x="{t[0]:.0f}" y="{t[1]+4:.0f}" text-anchor="middle" font-size="11">tank</text>')
    # Two side by side stand 18 m apart, so their signs move apart to stay readable.
    spots = {s["Site"]: list(at(float(s["X"]), float(s["Y"]))) for s in sites if s["Kind"]}
    for a in spots.values():
        for b in spots.values():
            d = math.dist(a, b)
            if a is not b and d < 33:
                f = (33 - d) / 2 / d; dx, dy = (b[0] - a[0]) * f, (b[1] - a[1]) * f
                a[0] -= dx; a[1] -= dy; b[0] += dx; b[1] += dy
    for s in sites:
        if s["Kind"]:
            a = spots[s["Site"]]; out.append(sign(s["Kind"], *a) + f'<text x="{a[0]:.0f}" y="{a[1]+28:.0f}" text-anchor="middle" font-size="12" stroke="#fff6e0" stroke-width="3" paint-order="stroke">{s["Site"]}</text>')
    return "".join(out) + f'</g><text x="{x0+6}" y="{y0+21}" font-size="19">{m["DisplayName"]}</text>'


if __name__ == "__main__":
    maps, body = table("maps"), []
    for i, m in enumerate(maps): body.append(one(m, 10 + i % 2 * (W + 14), 54 + i // 2 * (H + 14)))
    names = {"Crowds": "Crowds", "Strong": "Strong", "Slow": "Slow", "Flyers": "Flyers", "Far": "Far", "Xp": "XP"}
    key = "".join(sign(k, 28 + i * 118, 27, 13) + f'<text x="{48+i*118}" y="33" font-size="17">{names[k]}</text>' for i, k in enumerate(COLOR))
    high = 60 + math.ceil(len(maps) / 2) * (H + 14)
    out = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {2*W+34} {high}" font-family="sans-serif" font-weight="700" fill="#14203a"><rect width="100%" height="100%" fill="#fff6e0"/>{key}<circle cx="750" cy="27" r="3" fill="#8c8a7c"/><text x="760" y="33" font-size="17">old square, only ground now</text>{"".join(body)}</svg>\n'
    (Path(__file__).parent / "maps.svg").write_text(out, encoding="utf-8")
