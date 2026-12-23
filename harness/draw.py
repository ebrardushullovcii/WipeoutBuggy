"""Pictures from above and a film to scrub through, out of what the rounds wrote down."""
import base64, colorsys, io, json, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SEA, SHALLOW = np.array([58, 134, 168.0]), np.array([112, 186, 200.0])
LAND, HIGH, DESERT, PEAK = np.array([214, 201, 160.0]), np.array([156, 178, 122.0]), np.array([219, 170, 122.0]), np.array([176, 104, 74.0])
# Big or special ones have their own color, everybody else is an ordinary surfer.
COLORS = {"Surfer": "#e8590c", "SurferNoodles": "#f08c00", "SurferKitchen": "#d9480f", "SmallSurfer": "#ffa94d", "TowerBreaker": "#862e9c", "CarHunter": "#c2255c", "KiteSurfer": "#1971c2", "CrowdCarrier": "#5f3dc4", "RubberSurfer": "#212529", "SurferLeader": "#e03131", "ChainSurfer": "#5c940d"}


def color(kind):
    if kind in COLORS:
        return COLORS[kind]
    h = sum(ord(c) * (i + 3) for i, c in enumerate(kind)) % 360
    return "#%02x%02x%02x" % tuple(int(v * 255) for v in colorsys.hls_to_rgb(h / 360, 0.38, 0.75))


def font(size):
    for f in ("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default(size)


class Ground:
    """A map from above. X goes right and Y up, in the metres every table and report uses."""

    def __init__(self, name, tool):
        keep = tool.RUNS / "ground"
        keep.mkdir(parents=True, exist_ok=True)
        raw = keep / f"{name}.bin"
        if not raw.exists():
            subprocess.run([str(tool.BUILD / "play"), "above", str(tool.REPO), str(tool.maps()), name, str(raw)], check=True)
        b = raw.read_bytes()
        w, h = np.frombuffer(b, "<i4", 2)
        self.left, self.top, self.scale, water = np.frombuffer(b, "<f4", 4, 8)
        a = np.frombuffer(b, "<f4", w * h * 3, 24).reshape(h, w, 3)
        z, light = a[..., 0], a[..., 1]
        t = np.clip((z - water) / 28, 0, 1)[..., None]
        low, high = (DESERT, PEAK) if name == "Redwater" else (LAND, HIGH)
        rgb = (low * (1 - t) + high * t) * (0.45 + 0.65 * np.clip(light, 0, 1))[..., None]
        deep = np.clip((water - z) / 4, 0, 1)[..., None]
        rgb = np.where((z < water)[..., None], SHALLOW * (1 - deep) + SEA * deep, rgb)
        self.picture = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))

    def at(self, x, y):
        return float((x - self.left) * self.scale), float((-y - self.top) * self.scale)


def dot(d, p, r, fill, line="white", w=2):
    d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=fill, outline=line, width=w)


def moment(ground, m, title):
    """One moment, the way the game saves it."""
    im = ground.picture.copy()
    d = ImageDraw.Draw(im, "RGBA")
    cm = lambda o: ground.at(o["x"] / 100, -o["y"] / 100)
    who = m.get("moment", {})
    counts = {}
    tank = TANK.get(m["map"])
    if tank:
        p = ground.at(*tank)
        d.rectangle((p[0] - 26, p[1] - 26, p[0] + 26, p[1] + 26), fill="#1864ab", outline="white", width=4)
        d.text(p, f"{m['tank'] / m['tankMax'] * 100:.0f}%", fill="white", font=font(20), anchor="mm")
    for c in m.get("chests", []):
        p = cm(c)
        d.rectangle((p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9), fill="#fcc419", outline="black", width=2)
    for s in who.get("surfers", []):
        if "x" not in s:
            continue
        counts[s["kind"]] = counts.get(s["kind"], 0) + 1
        dot(d, cm(s), 6 if s.get("most", 1) < 600 else 11, color(s["kind"]))
    for t in m.get("towers", []):
        p = cm(t)
        full = "#e8590c" if max(t["a"], t["b"]) >= 6 else "#087f5b" if t["a"] + t["b"] >= 3 else "#74b89e"
        d.regular_polygon((p[0], p[1], 19), 6, fill="#868e96" if t.get("out") else full, outline="white", width=3)
        label(d, (p[0], p[1] + 30), f"{t['kind']} {t['a']}/{t['b']}", 17)
    if "car" in who:
        c = who["car"]
        p, a = cm(c), np.radians(c.get("yaw", 0))
        f, s = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        d.polygon([tuple(np.array(p) + v) for v in (f * 26, -f * 16 + s * 14, -f * 8, -f * 16 - s * 14)], fill="#ffd43b", outline="black", width=3)
    band = Image.new("RGB", (im.width, 96), "#212529")
    d = ImageDraw.Draw(band)
    d.text((24, 28), title, fill="white", font=font(30), anchor="lm")
    x = 24
    for k, n in sorted(counts.items(), key=lambda v: -v[1])[:9]:
        dot(d, (x + 8, 70), 8, color(k), w=0)
        d.text((x + 24, 70), f"{n} {k}", fill="#dee2e6", font=font(20), anchor="lm")
        x += 46 + d.textlength(f"{n} {k}", font=font(20))
    out = Image.new("RGB", (im.width, im.height + 96))
    out.paste(band, (0, 0))
    out.paste(im, (0, 96))
    return out


def label(d, p, text, size):
    f = font(size)
    w = d.textlength(text, font=f) / 2 + 6
    d.rounded_rectangle((p[0] - w, p[1] - size * 0.7, p[0] + w, p[1] + size * 0.7), 5, fill=(33, 37, 41, 200))
    d.text(p, text, fill="white", font=f, anchor="mm")


TANK = {}


def scenario(path, s, rounds, first, o, tool):
    """The moments of the first round of every variant as pictures, and its film as one page."""
    for t in [__import__("scenario").Tables().get("maps")]:
        at = {h: i for i, h in enumerate(t[0])}
        TANK.update({r[0]: (float(r[at["TankX"]]), float(r[at["TankY"]])) for r in t[1:]})
    want = {**s, "jobs": [{**j, "film": j.get("film", 0.25), "moments": True} for j in s["jobs"]]}
    tool.play(path, want, 1, first, o.workers, True)
    out = tool.RUNS / Path(path).stem / "pictures"
    out.mkdir(parents=True, exist_ok=True)
    for job, rows in tool.load(path, want, 1, first):
        if not rows:
            continue
        ground, r = Ground(job["map"], tool), rows[0]
        safe = "".join(c if c.isalnum() else "-" for c in job["name"])[:50]
        for i, m in enumerate(r.get("moments", [])):
            who = m.get("moment", {})
            fights = who.get("fights")
            text = f"{job['name']}: {who.get('what', '')}, wave {m['wave'] + (1 if fights else 0)}, {who.get('seconds', 0):.0f} s, {m['xp']} XP"
            moment(ground, m, text).save(out / f"{safe}-{i:02}-{who.get('what', 'moment')}.png")
            # The same moment as a file the real game opens with -RoundFrom=
            (out / f"{safe}-{i:02}-{who.get('what', 'moment')}.json").write_text(json.dumps({"version": 1, "round": m}), encoding="utf-8")
        if r.get("film"):
            (out / f"{safe}.html").write_text(film(ground, job, r), encoding="utf-8")
        print(f"{job['name']}: {len(r.get('moments', []))} pictures and a film, {r['result']} in wave {r['wave']}")
    print(out)


def film(ground, job, r):
    b = io.BytesIO()
    ground.picture.save(b, "JPEG", quality=82)
    kinds = sorted({s[0] for f in r["film"] for s in f["surfers"]})
    towers = sorted({t[0] for f in r["film"] for t in f["towers"]})
    slim, was = [], None
    for f in r["film"]:
        t = [[towers.index(x[0])] + x[1:] for x in f["towers"]]
        slim.append([f["t"], f["wave"], f["tank"], f["xp"], f["kills"], f["car"], [v for s in f["surfers"] for v in (kinds.index(s[0]), s[1], s[2], s[3])], t if t != was else 0])
        was = t
    data = {"title": job["name"], "result": f"{r['result']} in wave {r['wave']}", "kinds": kinds, "colors": [color(k) for k in kinds], "towers": towers, "tank": TANK.get(job["map"]), "left": float(ground.left), "top": float(ground.top), "scale": float(ground.scale), "frames": slim,
            "events": [[e["t"], e["wave"], e["what"], e.get("tower") or e.get("took") or ""] for e in r.get("events", []) if "t" in e]}
    page = (Path(__file__).parent / "film.html").read_text(encoding="utf-8")
    return page.replace("/*DATA*/null", json.dumps(data, separators=(",", ":")).replace("</", "<\\/")).replace("GROUND", "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode())
