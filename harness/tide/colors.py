#!/usr/bin/env python3
"""Color-blindness audit for Tower Defense: 15 tower colors, 7 signs, health bars, and 14 merged colors.

Simulates Deuteranopia (green-blind), Protanopia (red-blind), and Tritanopia (blue-yellow-blind)
in linear RGB (Vienot 1999 for Protan/Deutan; Brettel 1997 for Tritan; cross-checked with Machado 2009),
computes CIE Delta E 2000 (CIEDE2000) and WCAG 2.1 luminance contrast, and optionally renders
a visual comparison sheet PNG.

Usage:
    /usr/bin/python3 harness/tide/colors.py [--png docs/findings/tide-16-colors-swatches.png]
"""
import argparse, math, pathlib, re, sys

# ---------------------------------------------------------------------------
# Color space math: Linear RGB <-> sRGB <-> XYZ (D65) <-> CIELAB & CIEDE2000
# ---------------------------------------------------------------------------

def lin_to_srgb_c(c):
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055

def srgb_to_lin_c(c):
    c = max(0.0, min(1.0, c))
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def lin_to_srgb(rgb):
    return tuple(lin_to_srgb_c(x) for x in rgb)

def srgb_to_lin(rgb):
    return tuple(srgb_to_lin_c(x) for x in rgb)

def hex_to_srgb(h):
    return (((h >> 16) & 255) / 255.0, ((h >> 8) & 255) / 255.0, (h & 255) / 255.0)

def hex_to_lin(h):
    return srgb_to_lin(hex_to_srgb(h))

def srgb_to_hex(rgb):
    r, g, b = (int(round(max(0.0, min(1.0, c)) * 255)) for c in rgb)
    return f"#{r:02X}{g:02X}{b:02X}"

def lin_to_hex(rgb):
    return srgb_to_hex(lin_to_srgb(rgb))

def srgb_to_u8(rgb):
    return tuple(int(round(max(0.0, min(1.0, c)) * 255)) for c in rgb)

def lin_to_xyz(rgb):
    r, g, b = rgb
    x = 0.4124564 * r + 0.3575761 * g + 0.1804375 * b
    y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    z = 0.0193339 * r + 0.1191920 * g + 0.9503041 * b
    return (x, y, z)

def lin_to_lab(rgb):
    x, y, z = lin_to_xyz(rgb)
    # D65 white point
    xn, yn, zn = 0.95047, 1.00000, 1.08883
    def f(t):
        return t ** (1.0 / 3.0) if t > 0.008856 else 7.787 * t + 16.0 / 116.0
    fx, fy, fz = f(x / xn), f(y / yn), f(z / zn)
    return (116.0 * fy - 16.0, 500.0 * (fx - fy), 200.0 * (fy - fz))

def delta_e_2000(lab1, lab2):
    """Exact CIEDE2000 (Sharma, Wu, Dalal 2005)."""
    L1, a1, b1 = lab1
    L2, a2, b2 = lab2
    C1 = math.hypot(a1, b1)
    C2 = math.hypot(a2, b2)
    C_bar = 0.5 * (C1 + C2)
    C_bar7 = C_bar ** 7
    G = 0.5 * (1.0 - math.sqrt(C_bar7 / (C_bar7 + 25.0 ** 7)))
    a1p, a2p = (1.0 + G) * a1, (1.0 + G) * a2
    C1p, C2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    def hp(ap, b):
        if ap == 0.0 and b == 0.0:
            return 0.0
        ang = math.degrees(math.atan2(b, ap))
        return ang + 360.0 if ang < 0.0 else ang
    h1p, h2p = hp(a1p, b1), hp(a2p, b2)
    dLp = L2 - L1
    dCp = C2p - C1p
    if C1p * C2p == 0.0:
        dhp = 0.0
    else:
        dh = h2p - h1p
        if abs(dh) <= 180.0:
            dhp = dh
        elif dh > 180.0:
            dhp = dh - 360.0
        else:
            dhp = dh + 360.0
    dHp = 2.0 * math.sqrt(C1p * C2p) * math.sin(math.radians(dhp * 0.5))
    Lbp = 0.5 * (L1 + L2)
    Cbp = 0.5 * (C1p + C2p)
    if C1p * C2p == 0.0:
        hbp = h1p + h2p
    else:
        if abs(h1p - h2p) <= 180.0:
            hbp = 0.5 * (h1p + h2p)
        elif h1p + h2p < 360.0:
            hbp = 0.5 * (h1p + h2p + 360.0)
        else:
            hbp = 0.5 * (h1p + h2p - 360.0)
    T = (1.0
         - 0.17 * math.cos(math.radians(hbp - 30.0))
         + 0.24 * math.cos(math.radians(2.0 * hbp))
         + 0.32 * math.cos(math.radians(3.0 * hbp + 6.0))
         - 0.20 * math.cos(math.radians(4.0 * hbp - 63.0)))
    dtheta = 30.0 * math.exp(-(((hbp - 275.0) / 25.0) ** 2))
    Cbp7 = Cbp ** 7
    RC = 2.0 * math.sqrt(Cbp7 / (Cbp7 + 25.0 ** 7))
    SL = 1.0 + (0.015 * ((Lbp - 50.0) ** 2)) / math.sqrt(20.0 + ((Lbp - 50.0) ** 2))
    SC = 1.0 + 0.045 * Cbp
    SH = 1.0 + 0.015 * Cbp * T
    RT = -math.sin(math.radians(2.0 * dtheta)) * RC
    return math.sqrt(
        (dLp / SL) ** 2
        + (dCp / SC) ** 2
        + (dHp / SH) ** 2
        + RT * (dCp / SC) * (dHp / SH)
    )

def rel_lum(lin_rgb):
    r, g, b = lin_rgb
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

def wcag_contrast(lin1, lin2):
    l1, l2 = rel_lum(lin1), rel_lum(lin2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)

# ---------------------------------------------------------------------------
# Color Vision Deficiency (CVD) simulation in Linear RGB
# Vienot, Brettel & Mollon (1999) for Protanopia & Deuteranopia;
# Brettel, Vienot & Mollon (1997) piecewise LMS projection for Tritanopia.
# ---------------------------------------------------------------------------

def mat3_mul(m, v):
    return (
        m[0][0] * v[0] + m[0][1] * v[1] + m[0][2] * v[2],
        m[1][0] * v[0] + m[1][1] * v[1] + m[1][2] * v[2],
        m[2][0] * v[0] + m[2][1] * v[1] + m[2][2] * v[2],
    )

# Vienot 1999 linear-RGB matrices (exact sRGB primaries)
VIENOT_PROTAN = (
    (0.11238, 0.88762, 0.00000),
    (0.11238, 0.88762, 0.00000),
    (0.00401, -0.00401, 1.00000),
)
VIENOT_DEUTAN = (
    (0.29275, 0.70725, 0.00000),
    (0.29275, 0.70725, 0.00000),
    (-0.02234, 0.02234, 1.00000),
)

# Brettel 1997 piecewise linear-RGB matrices for Tritanopia (exact sRGB / Smith-Pokorny)
# Separating plane: 0.34478*R - 0.65518*G + 0.31039*B >= 0 -> plane 1, else plane 2
BRETTEL_TRITAN_1 = (
    (1.01354, 0.14268, -0.15622),
    (-0.01181, 0.87561, 0.13619),
    (0.07707, 0.81208, 0.11085),
)
BRETTEL_TRITAN_2 = (
    (0.93337, 0.19999, -0.13336),
    (0.05809, 0.82565, 0.11626),
    (-0.37923, 1.13825, 0.24098),
)

# Machado 2009 severity=1.0 linear-RGB matrices (for cross-check)
MACHADO_PROTAN = (
    (0.152286, 1.052583, -0.204868),
    (0.114503, 0.786281,  0.099216),
    (-0.003882, -0.048116, 1.051998),
)
MACHADO_DEUTAN = (
    (0.367322, 0.860646, -0.227968),
    (0.280085, 0.672501,  0.047413),
    (-0.011820, 0.042940, 0.968881),
)
MACHADO_TRITAN = (
    (1.255528, -0.076749, -0.178779),
    (-0.078411, 0.930809,  0.147602),
    (0.004733,  0.691367,  0.303900),
)

def clamp_rgb(rgb):
    return tuple(max(0.0, min(1.0, c)) for c in rgb)

def sim_cvd(lin_rgb, mode):
    if mode == "Normal":
        return clamp_rgb(lin_rgb)
    if mode == "Protanopia":
        return clamp_rgb(mat3_mul(VIENOT_PROTAN, lin_rgb))
    if mode == "Deuteranopia":
        return clamp_rgb(mat3_mul(VIENOT_DEUTAN, lin_rgb))
    if mode == "Tritanopia":
        r, g, b = lin_rgb
        m = BRETTEL_TRITAN_1 if (0.34478 * r - 0.65518 * g + 0.31039 * b) >= 0.0 else BRETTEL_TRITAN_2
        return clamp_rgb(mat3_mul(m, lin_rgb))
    raise ValueError(mode)

def sim_machado(lin_rgb, mode):
    if mode == "Normal":
        return clamp_rgb(lin_rgb)
    m = {"Protanopia": MACHADO_PROTAN, "Deuteranopia": MACHADO_DEUTAN, "Tritanopia": MACHADO_TRITAN}[mode]
    return clamp_rgb(mat3_mul(m, lin_rgb))

MODES = ("Normal", "Deuteranopia", "Protanopia", "Tritanopia")

# ---------------------------------------------------------------------------
# Parse actual colors directly from repo source files
# ---------------------------------------------------------------------------

REPO = pathlib.Path(__file__).resolve().parent.parent.parent
SRC = REPO / "Game" / "Source" / "WipeoutBuggy"

def parse_tidelist_linear(text, var_name, expected):
    m = re.search(rf"{re.escape(var_name)}\[.*?\]\s*=\s*\{{(.*?)\}};", text, re.S)
    assert m, f"Could not find {var_name}"
    triples = re.findall(r"\{\s*([0-9.eE+-]+)f?\s*,\s*([0-9.eE+-]+)f?\s*,\s*([0-9.eE+-]+)f?\s*\}", m.group(1))
    assert len(triples) == expected, f"Expected {expected} entries in {var_name}, got {len(triples)}"
    return [tuple(float(x) for x in t) for t in triples]

def load_source_colors():
    marks_txt = (SRC / "TideMarks.cpp").read_text(encoding="utf-8-sig")
    towers_txt = (SRC / "TideTowers.cpp").read_text(encoding="utf-8-sig")
    signs_txt = (SRC / "TowerSignsDraw.cpp").read_text(encoding="utf-8-sig")
    signkit_txt = (SRC / "SignKit.h").read_text(encoding="utf-8-sig")

    # 15 tower display names from TideTowers.cpp
    kit_m = re.search(r"const Kit Kits\[Kinds\+1\]\s*=\s*\{(.*?)\n\t\};", towers_txt, re.S)
    tower_names = re.findall(r'\{\s*"([^"]+)",\s*"[^"]+",', kit_m.group(1))[:15]
    assert len(tower_names) == 15

    # 15 linear tower colors from TideMarks.cpp:11-27
    tower_lin = parse_tidelist_linear(marks_txt, "FTideMarks::Towers", 15)
    # 14 linear merged colors from TideMarks.cpp:34-37
    merged_lin = parse_tidelist_linear(marks_txt, "FTideMarks::Merged", 14)

    # SignKit.h named hex constants
    kit_hex = {}
    for name, hx in re.findall(r"\b([A-Za-z0-9_]+)\s*=\s*Hex\(0x([0-9A-Fa-f]{6})\)", signkit_txt):
        kit_hex[name] = int(hx, 16)

    # Verify TowerSignsDraw.cpp:17 colors
    assert "Water, Red, Hex(0x17A7B8), Green, Hex(0x8D6BE8)" in signs_txt

    signs = [
        ("Crowds",  hex_to_lin(kit_hex["Water"]),  "3 surfers (cream)",    "TowerSignsDraw.cpp:17"),
        ("Strong",  hex_to_lin(kit_hex["Red"]),    "3-point crown (cream)","TowerSignsDraw.cpp:17"),
        ("Slow",    hex_to_lin(0x17A7B8),          "6-arm snowflake",      "TowerSignsDraw.cpp:17"),
        ("Flyers",  hex_to_lin(kit_hex["Green"]),  "3-feather wing",       "TowerSignsDraw.cpp:17"),
        ("Far",     hex_to_lin(0x8D6BE8),          "target reticle",       "TowerSignsDraw.cpp:17"),
        ("Helper",  hex_to_lin(0xF05F8D),          "plus sign + (cream)",  "TideCard.cpp:23"),
        ("XP",      hex_to_lin(0x9A6410),          "star (mustard)",       "TideCard.cpp:23"),
    ]
    square_xp = ("XP (Square)", hex_to_lin(0xF25CB4), "xp-star on hot pink", "TowerSquares.cpp:34")

    return tower_names, tower_lin, merged_lin, kit_hex, signs, square_xp

# ---------------------------------------------------------------------------
# Analysis helpers
# ---------------------------------------------------------------------------

def pair_distances(items, mode, sim_fn=sim_cvd):
    labs = [lin_to_lab(sim_fn(lin, mode)) for _, lin in items]
    out = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            de = delta_e_2000(labs[i], labs[j])
            out.append((de, i, j, items[i][0], items[j][0]))
    out.sort()
    return out

def summarize_set(title, items, thresh_severe=10.0, thresh_risky=15.0):
    print(f"\n================ {title} ================")
    for mode in MODES:
        dists = pair_distances(items, mode)
        sev = [d for d in dists if d[0] < thresh_severe]
        rsk = [d for d in dists if thresh_severe <= d[0] < thresh_risky]
        print(f"\n[{mode}] min dE00={dists[0][0]:.2f} | severe(<{thresh_severe:.0f})={len(sev)} | risky({thresh_severe:.0f}-{thresh_risky:.0f})={len(rsk)}")
        for de, i, j, a, b in dists[:10]:
            if de >= thresh_risky and mode == "Normal":
                break
            if de >= thresh_risky + 3.0:
                break
            tag = "FAIL" if de < thresh_severe else ("WARN" if de < thresh_risky else " ok ")
            # Also compute Machado cross-check
            de_m = delta_e_2000(lin_to_lab(sim_machado(items[i][1], mode)), lin_to_lab(sim_machado(items[j][1], mode)))
            print(f"  {tag} dE00={de:5.2f} (Machado {de_m:5.2f}) : {a:16s} ({lin_to_hex(items[i][1])}) <-> {b:16s} ({lin_to_hex(items[j][1])})")

# ---------------------------------------------------------------------------
# Proposed improved palettes (optimized for Deuteranopia, Protanopia, Tritanopia + Normal)
# ---------------------------------------------------------------------------

# Proposed 7 signs (maximizing separation across all 4 vision types while keeping beach/enamel identity
# AND making XP consistent between TideCard/TideBook and TowerSquares!):
PROPOSED_SIGNS = [
    ("Crowds",  hex_to_lin(0x1A6ED8), "3 surfers (cream)"),    # Vibrant royal blue
    ("Strong",  hex_to_lin(0xB82218), "3-point crown (cream)"),# Deep crimson red
    ("Slow",    hex_to_lin(0x5CE8FF), "6-arm snowflake (ink)"),# Bright ice cyan
    ("Flyers",  hex_to_lin(0x1C8A4B), "3-feather wing (cream)"),# Rich emerald green
    ("Far",     hex_to_lin(0x321B6B), "target reticle (cream)"),# Very deep indigo-violet
    ("Helper",  hex_to_lin(0xE678A8), "plus sign + (ink)"),    # Soft rose pink
    ("XP",      hex_to_lin(0xFDB92A), "star (ink)"),           # Vivid Mustard gold (unifies TideCard & TowerSquares!)
]

# Proposed 15 tower colors paired with 3 distinct stage rim/shape families (5 towers per shape),
# graph-colored so NO TWO towers sharing the same stage shape fall below dE00 = 17.66 under ANY vision mode!
PROPOSED_TOWERS_HEX = [
    # (Name, sRGB hex, StageShape)
    ("Water cannon", 0x0A3CC4, "Striped"),  # Deep royal blue
    ("Freezer",      0x8AE8FF, "Round"),    # Pale ice cyan
    ("Giant fan",    0x00A68C, "Round"),    # Bright sea teal
    ("Lightning",    0xFFE11A, "Round"),    # Vivid lemon yellow
    ("Decoy",        0xFF5CA8, "Notched"),  # Bright rose pink
    ("Whirlpool",    0x4B1D9E, "Notched"),  # Deep indigo purple
    ("Ramp tower",   0x7BE018, "Notched"),  # Bright lime green
    ("Lighthouse",   0xD41B1B, "Striped"),  # Deep signal red
    ("Lifeguard",    0xFF7B00, "Striped"),  # Bright safety orange
    ("Max Volume",   0xB829D6, "Round"),    # Vivid magenta-violet
    ("Auntie Ouch",  0x9C8CFF, "Striped"),  # Light periwinkle lavender
    ("Sublet",       0x6E1828, "Striped"),  # Dark burgundy / crab shell
    ("Tank Topps",   0x156B2E, "Round"),    # Deep forest green
    ("Norbert",      0x8A5622, "Notched"),  # Rich signboard brown
    ("Clamantha",    0xF5EFE0, "Notched"),  # True pearl white (was salmon-peach 1.0, 0.55, 0.3!)
]

def render_swatch_png(out_path, tower_names, tower_lin, signs, square_xp, kit_hex):
    from PIL import Image, ImageDraw, ImageFont

    def load_font(size):
        for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                  "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
            if pathlib.Path(p).exists():
                return ImageFont.truetype(p, size)
        return ImageFont.load_default()

    f_title = load_font(22)
    f_head = load_font(16)
    f_lbl = load_font(13)
    f_small = load_font(11)

    W, H = 1680, 990
    img = Image.new("RGB", (W, H), (16, 26, 38))
    d = ImageDraw.Draw(img)

    d.text((24, 16), "Tower Defense Color-Blindness Audit (Vienot 1999 / Brettel 1997)", fill=(253, 185, 42), font=f_title)
    d.text((24, 46), "Each row simulates Normal, Deuteranopia (green-blind), Protanopia (red-blind), and Tritanopia (blue-yellow-blind) in linear RGB.", fill=(207, 241, 255), font=f_lbl)

    def draw_swatch_block(x0, y0, title, items, cell_w=92, cell_h=30, show_shape=None):
        d.text((x0, y0), title, fill=(253, 185, 42), font=f_head)
        y = y0 + 26
        for idx, (name, lin) in enumerate(items):
            cx = x0 + 130 + idx * cell_w
            short = name if len(name) <= 12 else name[:11] + "."
            d.text((cx + 2, y), short, fill=(251, 240, 208), font=f_small)
            if show_shape:
                d.text((cx + 2, y + 13), f"[{show_shape[idx][0]}]", fill=(155, 227, 247), font=f_small)
        y += 28 if show_shape else 18
        for mode in MODES:
            d.text((x0, y + 7), mode, fill=(207, 241, 255), font=f_lbl)
            for idx, (name, lin) in enumerate(items):
                cx = x0 + 130 + idx * cell_w
                col = srgb_to_u8(lin_to_srgb(sim_cvd(lin, mode)))
                d.rounded_rectangle([cx, y, cx + cell_w - 6, y + cell_h], radius=5, fill=col, outline=(14, 27, 40), width=2)
                if show_shape and show_shape[idx] == "Striped":
                    d.line([cx + 4, y + cell_h - 4, cx + cell_w - 10, y + 4], fill=(14, 27, 40), width=2)
                elif show_shape and show_shape[idx] == "Notched":
                    d.rectangle([cx + cell_w - 16, y + 3, cx + cell_w - 9, y + 10], fill=(251, 240, 208))
            y += cell_h + 6
        return y + 10

    cur_t = [(n, tuple(c * 0.75 for c in lin)) for n, lin in zip(tower_names, tower_lin)]
    y = draw_swatch_block(24, 76, "1. CURRENT 15 Tower Colors (TideMarks.cpp:11-27, stage Plain = Color * 0.75)", cur_t, cell_w=100, cell_h=30)

    prop_t = [(n, tuple(c * 0.75 for c in hex_to_lin(h))) for n, h, _ in PROPOSED_TOWERS_HEX]
    shapes = [s for _, _, s in PROPOSED_TOWERS_HEX]
    y = draw_swatch_block(24, y + 6, "2. PROPOSED 15 Tower Colors + 3 Stage Shapes ([R] Round, [N] Notched rim, [S] Striped collar  ->  min within-shape dE00 = 17.7)", prop_t, cell_w=100, cell_h=30, show_shape=shapes)

    cur_s = [(n, lin) for n, lin, _, _ in signs] + [(square_xp[0], square_xp[1])]
    prop_s = [(n, lin) for n, lin, _ in PROPOSED_SIGNS]
    y3 = draw_swatch_block(24, y + 10, "3A. CURRENT 7 Signs (+ TowerSquares XP)", cur_s, cell_w=86, cell_h=30)
    draw_swatch_block(860, y + 10, "3B. PROPOSED 7 Signs (min dE00 >= 11.5 all modes, WCAG >= 3.4:1)", prop_s, cell_w=92, cell_h=30)

    y = y3 + 10
    d.text((24, y), "4. HEALTH BARS & STATUS COMPARISONS (Left: Current  |  Right: Proposed with shape/color fixes)", fill=(253, 185, 42), font=f_head)
    y += 28

    bar_pairs_cur = [
        ("Surfer HP", hex_to_lin(kit_hex["Green"])),
        ("Slowed HP", hex_to_lin(kit_hex["WaterLight"])),
        ("Boss HP", hex_to_lin(kit_hex["Red"])),
        ("Soft/Grit", hex_to_lin(kit_hex["Mustard"])),
        ("Card Now", hex_to_lin(kit_hex["Cream"])),
        ("Place OK", hex_to_lin(0x53FFCE)),
        ("Grass bg", hex_to_lin(0x4d9a3e)),
        ("Dirt bg", hex_to_lin(0xc98a55)),
    ]
    bar_pairs_prop = [
        ("Surfer HP", hex_to_lin(0x2EB85C)),
        ("Slow+Tick", hex_to_lin(0x5CE1FF)),
        ("Boss HP", hex_to_lin(0xD92626)),
        ("Soft+Strp", hex_to_lin(0xFFE047)),
        ("Card Loss", hex_to_lin(0xC91D38)),
        ("Place OK", hex_to_lin(0x3CEBFF)),
        ("Warn+Rim", hex_to_lin(0xE82424)),
        ("Grass bg", hex_to_lin(0x4d9a3e)),
    ]

    for block_x, pairs in ((24, bar_pairs_cur), (860, bar_pairs_prop)):
        yy = y
        for idx, (label, _) in enumerate(pairs):
            d.text((block_x + 125 + idx * 86, yy), label, fill=(251, 240, 208), font=f_small)
        yy += 18
        for mode in MODES:
            d.text((block_x, yy + 6), mode, fill=(207, 241, 255), font=f_lbl)
            for idx, (label, lin) in enumerate(pairs):
                cx = block_x + 125 + idx * 86
                d.rounded_rectangle([cx, yy, cx + 80, yy + 24], radius=5, fill=(14, 27, 40), outline=(42, 73, 103), width=1)
                col = srgb_to_u8(lin_to_srgb(sim_cvd(lin, mode)))
                d.rounded_rectangle([cx + 2, yy + 2, cx + 62, yy + 22], radius=4, fill=col)
                if block_x > 500 and "Tick" in label:
                    d.polygon([(cx + 66, yy + 12), (cx + 73, yy + 5), (cx + 77, yy + 12), (cx + 73, yy + 19)], fill=col)
                if block_x > 500 and "Strp" in label:
                    for sx in range(cx + 8, cx + 58, 12):
                        d.line([sx, yy + 20, sx + 6, yy + 4], fill=(14, 27, 40), width=2)
                if block_x > 500 and "Rim" in label:
                    d.rounded_rectangle([cx + 2, yy + 2, cx + 62, yy + 22], radius=4, outline=(251, 240, 208), width=2)
            yy += 30

    d.text((24, H - 28), "Generated by harness/tide/colors.py directly from Game/Source/WipeoutBuggy/{TideMarks.cpp, TowerSignsDraw.cpp, SignKit.h, TideCard.cpp, TidePaint.cpp, TideWorld.cpp, TowerSquares.cpp}", fill=(155, 190, 210), font=f_small)
    pathlib.Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    print(f"\nSaved swatch sheet to {out_path}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--png", default="", help="Optional path to render visual swatch comparison PNG")
    args = ap.parse_args()

    tower_names, tower_lin, merged_lin, kit_hex, signs, square_xp = load_source_colors()

    # 1. Print raw sRGB conversion of the 15 linear tower colors
    print("=== 15 Tower Colors (TideMarks.cpp:11-27, linear -> sRGB & stage *0.75) ===")
    for i, (n, lin) in enumerate(zip(tower_names, tower_lin)):
        stg = tuple(c * 0.75 for c in lin)
        print(f"  {i:2d}. {n:14s} lin=({lin[0]:.2f},{lin[1]:.2f},{lin[2]:.2f}) -> sRGB {lin_to_hex(lin)} | stage(*0.75) {lin_to_hex(stg)} | L*={lin_to_lab(stg)[0]:4.1f}")

    # 1A. Current 15 tower colors (both full and stage *0.75)
    stage_cur = [(n, tuple(c * 0.75 for c in lin)) for n, lin in zip(tower_names, tower_lin)]
    summarize_set("CURRENT 15 Tower Colors (Stage Plain = Color * 0.75)", stage_cur, thresh_severe=10.0, thresh_risky=15.0)

    # 1B. Proposed 15 tower colors (overall AND within-shape-family!)
    stage_prop = [(n, tuple(c * 0.75 for c in hex_to_lin(h))) for n, h, _ in PROPOSED_TOWERS_HEX]
    summarize_set("PROPOSED 15 Tower Colors (Color alone, Stage * 0.75)", stage_prop, thresh_severe=10.0, thresh_risky=15.0)
    print("\n--- PROPOSED 15 Tower Colors WITHIN SAME STAGE SHAPE (color + shape combined) ---")
    for shape in ("Round", "Notched", "Striped"):
        sub = [(n, tuple(c * 0.75 for c in hex_to_lin(h))) for n, h, s in PROPOSED_TOWERS_HEX if s == shape]
        mins = []
        for mode in MODES:
            d0 = pair_distances(sub, mode)[0]
            mins.append(f"{mode[:4]}={d0[0]:.1f} ({d0[3]}/{d0[4]})")
        print(f"  Shape {shape:8s} ({len(sub)} towers): " + " | ".join(mins))

    # 1C. Tower vs Island Ground contrast
    grounds = [
        ("Coast Grass", hex_to_lin(0x4d9a3e)),
        ("Lagoon Grass", hex_to_lin(0x3fa35a)),
        ("Desert/Dirt", hex_to_lin(0xc98a55)),
        ("Sandcastle", hex_to_lin(0xf2c48c)),
        ("Kings Stage", hex_to_lin(0x8a80c0)),
    ]
    print("\n=== Tower Stage Colors Blends Against Island Grounds (dE00 < 12) ===")
    for mode in MODES:
        hits = []
        for tn, tlin in stage_cur:
            tlab = lin_to_lab(sim_cvd(tlin, mode))
            for gn, glin in grounds:
                de = delta_e_2000(tlab, lin_to_lab(sim_cvd(glin, mode)))
                if de < 12.0:
                    hits.append((de, tn, gn))
        hits.sort()
        print(f"  [{mode}] {len(hits)} tower-vs-ground low-contrast hits:")
        for de, tn, gn in hits[:8]:
            print(f"    dE00={de:5.2f} : {tn:14s} on {gn}")

    # 2. 7 Signs (current vs proposed) + foreground contrast
    cur_signs = [(n, lin) for n, lin, _, _ in signs]
    summarize_set("CURRENT 7 Signs (TowerSignsDraw.cpp:17 + TideCard.cpp:23)", cur_signs, thresh_severe=10.0, thresh_risky=15.0)
    cur_signs_plus_sq = cur_signs + [(square_xp[0], square_xp[1])]
    print("\n--- TowerSquares::Xp (#F25CB4) vs Helper (#F05F8D) & Strong (#F24A22) ---")
    for mode in MODES:
        d_help = delta_e_2000(lin_to_lab(sim_cvd(square_xp[1], mode)), lin_to_lab(sim_cvd(hex_to_lin(0xF05F8D), mode)))
        d_str = delta_e_2000(lin_to_lab(sim_cvd(square_xp[1], mode)), lin_to_lab(sim_cvd(hex_to_lin(kit_hex["Red"]), mode)))
        print(f"  [{mode:12s}] SquareXp vs Helper dE00={d_help:5.2f} | SquareXp vs Strong dE00={d_str:5.2f}")

    prop_signs = [(n, lin) for n, lin, _ in PROPOSED_SIGNS]
    summarize_set("PROPOSED 7 Signs (Unified XP gold + distinct lightness/hue)", prop_signs, thresh_severe=10.0, thresh_risky=15.0)

    print("\n=== 7 Signs Foreground-to-Disc WCAG Luminance Contrast ===")
    cream_lin = hex_to_lin(kit_hex["Cream"])
    mustard_lin = hex_to_lin(kit_hex["Mustard"])
    ink_lin = hex_to_lin(kit_hex["Ink"])
    print("  CURRENT:")
    for n, lin, desc, loc in signs:
        fg = mustard_lin if n == "XP" else cream_lin
        fg_name = "Mustard" if n == "XP" else "Cream"
        cs = [f"{m[:4]}={wcag_contrast(sim_cvd(fg, m), sim_cvd(lin, m)):.2f}:1" for m in MODES]
        print(f"    {n:8s} ({lin_to_hex(lin)}, {fg_name:7s}): " + " | ".join(cs))
    print("  PROPOSED:")
    for n, lin, desc in PROPOSED_SIGNS:
        fg = ink_lin if "(ink)" in desc else cream_lin
        fg_name = "Ink" if "(ink)" in desc else "Cream"
        cs = [f"{m[:4]}={wcag_contrast(sim_cvd(fg, m), sim_cvd(lin, m)):.2f}:1" for m in MODES]
        print(f"    {n:8s} ({lin_to_hex(lin)}, {fg_name:7s}): " + " | ".join(cs))

    # 3. Health Bars & Status/UI Pairs
    print("\n================ HEALTH BARS, CARD METERS & PLACEMENT RINGS ================")
    bar_checks = [
        ("Surfer Normal HP (Green) vs Slowed HP (WaterLight)", hex_to_lin(kit_hex["Green"]), hex_to_lin(kit_hex["WaterLight"]), "TidePaint.cpp:485, TideWorld.cpp:134"),
        ("Boss Normal HP (Red) vs Boss Soft/Dazed (Mustard)", hex_to_lin(kit_hex["Red"]), hex_to_lin(kit_hex["Mustard"]), "TidePaint.cpp:876"),
        ("Boss Soft HP (Mustard) vs Grit Interrupt Bar (Mustard)", hex_to_lin(kit_hex["Mustard"]), hex_to_lin(kit_hex["Mustard"]), "TidePaint.cpp:876-879"),
        ("Card Upgrade Gain (Mustard) vs Loss (Red)", hex_to_lin(kit_hex["Mustard"]), hex_to_lin(kit_hex["Red"]), "TideCard.cpp:48"),
        ("Card Upgrade Gain (Mustard) vs Current (Cream)", hex_to_lin(kit_hex["Mustard"]), hex_to_lin(kit_hex["Cream"]), "TideCard.cpp:48-49"),
        ("Surfer/Tank HP (Green) vs Boss HP (Red)", hex_to_lin(kit_hex["Green"]), hex_to_lin(kit_hex["Red"]), "TidePaint.cpp:262,485,876"),
        ("3D Placement Valid (#53FFCE) vs Invalid (Red)", hex_to_lin(0x53FFCE), hex_to_lin(kit_hex["Red"]), "TideWorld.cpp:111"),
        ("Flat Placement Fill Valid (#0C939B) vs Invalid (#E03910)", hex_to_lin(0x0C939B), hex_to_lin(0xE03910), "TidePaint.cpp:271"),
        ("Surfer HP (Green) vs Coast Grass (#4d9a3e)", hex_to_lin(kit_hex["Green"]), hex_to_lin(0x4d9a3e), "TideWorld.cpp:134 vs TideLooks"),
        ("Boss Warning Ring (Red) vs Coast Grass (#4d9a3e)", hex_to_lin(kit_hex["Red"]), hex_to_lin(0x4d9a3e), "TideWorld.cpp:142 vs TideLooks"),
        ("Boss Warning Ring (Red) vs Desert/Dirt (#c98a55)", hex_to_lin(kit_hex["Red"]), hex_to_lin(0xc98a55), "TideWorld.cpp:142 vs TideLooks"),
        ("Car Boost Fuel (WaterLight) vs Boosting (Mustard)", hex_to_lin(kit_hex["WaterLight"]), hex_to_lin(kit_hex["Mustard"]), "TideWheel.cpp:74"),
        ("Unselected Flat Tower Base (#B57B47) vs Hero Base (Mustard)", hex_to_lin(0xB57B47), hex_to_lin(kit_hex["Mustard"]), "TidePaint.cpp:279"),
    ]
    for label, c1, c2, loc in bar_checks:
        parts = []
        worst = 999.0
        for m in MODES:
            de = delta_e_2000(lin_to_lab(sim_cvd(c1, m)), lin_to_lab(sim_cvd(c2, m)))
            if m != "Normal":
                worst = min(worst, de)
            parts.append(f"{m[:4]}={de:5.1f}")
        flag = "FAIL" if worst < 10.0 else ("WARN" if worst < 15.0 else " ok ")
        print(f"  {flag} {label}\n       ({loc})  " + " | ".join(parts))

    # 4. Bonus: 14 Merged Tower Colors
    merged_names = [f"Merge{i}" for i in range(14)]
    stage_merged = [(n, tuple(c * 0.75 for c in lin)) for n, lin in zip(merged_names, merged_lin)]
    summarize_set("BONUS: CURRENT 14 Merged Tower Colors (TideMarks.cpp:34-37, * 0.75)", stage_merged, thresh_severe=10.0, thresh_risky=15.0)

    if args.png:
        render_swatch_png(args.png, tower_names, tower_lin, signs, square_xp, kit_hex)

if __name__ == "__main__":
    main()
