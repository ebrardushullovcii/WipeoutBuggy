#!/usr/bin/env python3
"""Writes everything the two stores want to have about achievements and leaderboards, from data/trophies.csv and data/boards.csv:
    python3 stores/make.py            the lists and the icons (needs Pillow)
    python3 stores/make.py --check    says whether the lists in this folder still fit the tables. CI runs it, and it needs nothing
Nothing here is ever edited by hand. What to do with the files is in stores/README.md."""
import csv, io, math, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
GROUPS = {"Start": "#0C8784", "MapWins": "#2B86DC", "Skill": "#F24A22", "Collection": "#A95CF2", "LongHaul": "#FDB92A", "Secret": "#6CC24A",
          "Club": "#E0457B", "All": "#B3262E"}


def rows(name):
    with open(REPO / f"data/{name}.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def table(head, lines):
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(head)
    w.writerows(lines)
    return out.getvalue()


def bar(t):
    return t["Amount"] not in ("1", "All") and t["Hidden"] != "True"


def lists():
    trophies, boards = rows("trophies"), rows("boards")
    time = [b["Kind"] == "Time" for b in boards]
    return {
        "steam/achievements.csv": table(
            ["API Name", "Display Name", "Description", "Hidden", "Progress Stat", "Min", "Max", "Icon", "Icon while locked"],
            [[t["Name"], t["DisplayName"], t["What"], "Yes" if t["Hidden"] == "True" else "No", "n_" + t["Name"] if bar(t) else "", 0 if bar(t) else "", t["Amount"] if bar(t) else "",
              f"icons/{t['Name']}_ACHIEVED.png", f"icons/{t['Name']}_UNACHIEVED.png"] for t in trophies]),
        # The form of Steamworks' own "Upload" under Localization
        "steam/localization.csv": table(["api_name", "field", "english"], [[t["Name"], f, t[c]] for t in trophies for f, c in (("name", "DisplayName"), ("description", "What"))]),
        "steam/stats.csv": table(
            ["API Name", "Type", "Set By", "Increment Only", "Default", "Display Name"],
            [["n_" + t["Name"], "INT", "Client", "Yes", 0, t["What"]] for t in trophies if bar(t)]),
        "steam/leaderboards.csv": table(
            ["Name", "Community Name", "Sort Method", "Display Type", "Writes"],
            [[b["Name"], ("Race: " if z else "Endless: ") + b["DisplayName"], "Ascending" if z else "Descending", "Time (Milliseconds)" if z else "Numeric", "Client"] for b, z in zip(boards, time)]),
        "apple/achievements.csv": table(
            ["Reference Name", "Achievement ID", "Point Value", "Hidden", "Achievable More Than Once", "Title", "Pre-earned Description", "Earned Description", "Image"],
            [[t["Name"], t["Name"], t["Points"], "Yes" if t["Hidden"] == "True" else "No", "No", t["DisplayName"], t["What"], t["What"], f"icons/{t['Name']}.jpg"] for t in trophies]),
        "apple/leaderboards.csv": table(
            ["Reference Name", "Leaderboard ID", "Type", "Score Format Type", "Score Submission Type", "Sort Order", "Display Name", "Suffix"],
            [[b["Name"], b["Name"], "Classic", "Elapsed Time - To the Hundredth of a Second" if z else "Integer", "Best Score", "Low to High" if z else "High to Low",
              ("Race: " if z else "Endless: ") + b["DisplayName"], "" if z else "waves"] for b, z in zip(boards, time)]),
    }


# ---------------------------------------------------------------- the icons: an enamel sign, like every sign in the game, with one of the game's own pictures on it

def icons():
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
    ink, navy, cream, mustard = "#0E1B28", "#1D3349", "#FBF0D0", "#FDB92A"
    big = 1024
    art = REPO / "art/screens/unreal"
    face = ImageFont.truetype(str(REPO / "art/screens/fonts/BowlbyOne-Regular.ttf"), 560)

    def mix(a, b, k):
        a, b = [[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b)]
        return tuple(round(x + (y - x) * k) for x, y in zip(a, b))

    def sign(color, lit):
        im = Image.new("RGB", (big * 2, big * 2), ink)
        d = ImageDraw.Draw(im)
        n = big * 2
        d.rounded_rectangle([28, 28, n - 28, n - 28], 190, fill=color if lit else "#22384C")
        # Sunrays from the middle
        rays = Image.new("L", (n, n), 0)
        r = ImageDraw.Draw(rays)
        for i in range(16):
            a = math.tau * i / 16 + .1
            r.polygon([(n / 2, n / 2)] + [(n / 2 + math.cos(a + k) * n, n / 2 + math.sin(a + k) * n) for k in (0, math.tau / 32)], fill=255)
        plate = Image.new("L", (n, n), 0)
        ImageDraw.Draw(plate).rounded_rectangle([28, 28, n - 28, n - 28], 190, fill=255)
        im.paste(mix(color, cream, .3) if lit else mix("#22384C", cream, .07), (0, 0), ImageChops.multiply(rays, plate))
        d.rounded_rectangle([92, 92, n - 92, n - 92], 136, outline=cream if lit else "#5C7184", width=26)
        for x in (196, n - 196):
            for y in (196, n - 196):
                d.ellipse([x - 40, y - 40, x + 40, y + 40], fill=ink)
                d.ellipse([x - 28, y - 30, x + 28, y + 26], fill=cream if lit else "#8394A2")
        c, rad = n / 2, 712
        d.ellipse([c - rad - 26, c - rad - 26, c + rad + 26, c + rad + 26], fill=ink)
        d.ellipse([c - rad, c - rad, c + rad, c + rad], fill=(mustard if color != mustard else "#E08A2C") if lit else navy)
        d.ellipse([c - rad + 44, c - rad + 44, c + rad - 44, c + rad - 44], fill=cream if lit else "#2A4967")
        return im.resize((big, big), Image.LANCZOS)

    def picture(name):
        for f in ("", "icons/", "towers/"):
            p = art / f"{f}{name}.png"
            if p.exists():
                im = Image.open(p).convert("RGBA")
                im = im.crop(im.getbbox())
                k = min(640 / im.width, 640 / im.height, 620 * math.sqrt(2) / math.hypot(im.width, im.height) * 1.12)
                return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        sys.exit(f"There is no picture {name}")

    def put(plate, pic, lit):
        im = plate.copy()
        at = ((big - pic.width) // 2, (big - pic.height) // 2)
        alpha = pic.getchannel("A")
        full = Image.new("L", (big, big), 0)
        full.paste(alpha, at)
        shade = ImageChops.offset(full, 0, 16).filter(ImageFilter.GaussianBlur(9)).point(lambda v: v * .45)
        im.paste(ink, (0, 0), shade)
        if lit:
            im.paste(pic, at, pic)
        else:
            dark = Image.merge("RGB", [pic.convert("L").point(lambda v, m=m: round(18 + v * m)) for m in (.24, .30, .38)])
            im.paste(dark, at, alpha)
        return im

    for f in ("steam/icons", "apple/icons"):
        (HERE / f).mkdir(parents=True, exist_ok=True)
    wanted = set()
    plates = {}
    for t in rows("trophies"):
        color = GROUPS.get(t["Group"], "#0C8784")
        for lit in (True, False):
            plates.setdefault((color, lit), sign(color, lit))
        pic = picture(t["Icon"])
        on = put(plates[color, True], pic, True)
        if t["Hidden"] == "True":
            off = plates[color, False].copy()
            ImageDraw.Draw(off).text((big / 2, big / 2), "?", font=face, fill="#8394A2", anchor="mm")
        else:
            off = put(plates[color, False], pic, False)
        for kind, im in (("ACHIEVED", on), ("UNACHIEVED", off)):
            f = HERE / f"steam/icons/{t['Name']}_{kind}.png"
            im.resize((256, 256), Image.LANCZOS).quantize(200, dither=Image.Dither.FLOYDSTEINBERG).save(f, optimize=True)
            wanted.add(f)
        f = HERE / f"apple/icons/{t['Name']}.jpg"
        on.save(f, quality=86, optimize=True)
        wanted.add(f)
    for f in list((HERE / "steam/icons").glob("*.png")) + list((HERE / "apple/icons").glob("*.jpg")):
        if f not in wanted:
            f.unlink()
    print(f"{len(wanted)} icons")


if __name__ == "__main__":
    if "--check" in sys.argv:
        old = [n for n, text in lists().items() if not (HERE / n).exists() or (HERE / n).read_text(encoding="utf-8") != text]
        gone = [t["Name"] for t in rows("trophies") if not all((HERE / f).exists() for f in (f"steam/icons/{t['Name']}_ACHIEVED.png", f"steam/icons/{t['Name']}_UNACHIEVED.png", f"apple/icons/{t['Name']}.jpg"))]
        if old or gone:
            sys.exit(f"Run python3 stores/make.py again. Out of date: {', '.join(old) or 'no list'}. Without an icon: {', '.join(gone) or 'none'}.")
        print("The lists for the stores fit the tables.")
    else:
        for n, text in lists().items():
            (HERE / n).write_text(text, encoding="utf-8", newline="\n")
        icons()
