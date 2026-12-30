#!/usr/bin/env python3
"""Draws the stickers of Road Trip's stunts, souvenirs, rules and shop upgrades: python3 art/trip-icons/source/draw.py
Writes 512 px to art/trip-icons, 256 px to art/screens/img/icons (which the game imports) and overview.png. Needs Node with Playwright and Pillow."""
import json, math, pathlib, subprocess, tempfile
from PIL import Image

here = pathlib.Path(__file__).resolve().parent.parent; art = here.parent
INK, TEAL, MUST, CORAL, CREAM, NAVY, SKY, GREEN, GREY, DARK, PINK, WOOD, WHITE, PURPLE, RED = "#14202e #12938c #ffb92a #ff6b4f #fbeed0 #2f5680 #5ab4f5 #62b83e #a9b9c7 #3a4c60 #f58fb0 #c98a4b #ffffff #7c42c4 #dc3b35".split()

def tag(shape, fill, w=7): return f'<{shape} fill="{fill}" stroke="{INK}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
def c(x, y, r, f, w=7): return tag(f'circle cx="{x}" cy="{y}" r="{r}"', f, w)
def e(x, y, a, b, f, w=7): return tag(f'ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}"', f, w)
def r(x, y, a, b, f, rx=14, w=7): return tag(f'rect x="{x}" y="{y}" width="{a}" height="{b}" rx="{rx}"', f, w)
def p(d, f, w=7): return tag(f'path d="{d}"', f, w)
def line(d, col, w=16, ink=7):
    both = f'd="{d}" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    return (f'<path {both} stroke="{INK}" stroke-width="{w + 2 * ink}"/>' if ink else '') + f'<path {both} stroke="{col}" stroke-width="{w}"/>'
def g(inner, x=0, y=0, turn=0, size=1): return f'<g transform="translate({x} {y}) rotate({turn}) scale({size})">{inner}</g>'
def star(x, y, big, f, n=5, dent=.45, turn=-90, w=7):
    pts = [(x + (big if i % 2 == 0 else big * dent) * math.cos(math.radians(turn + i * 180 / n)), y + (big if i % 2 == 0 else big * dent) * math.sin(math.radians(turn + i * 180 / n))) for i in range(2 * n)]
    return tag('polygon points="' + " ".join(f"{a:.1f},{b:.1f}" for a, b in pts) + '"', f, w)
def word(s, x, y, px, f, w=0): return f'<text x="{x}" y="{y}" font-family="Sign" font-size="{px}" text-anchor="middle" fill="{f}"' + (f' stroke="{INK}" stroke-width="{w}" paint-order="stroke"' if w else '') + f'>{s}</text>'

# Shared pieces. Each sits around 0, 0.
def tyre(f=GREY, big=100): return c(0, 0, big, DARK) + "".join(g(r(-9, -big + 3, 18, 20, INK, 4, 0), turn=i * 30) for i in range(12)) + c(0, 0, big * .6, f) + c(0, 0, big * .2, MUST) + "".join(c(big * .4 * math.cos(i * 1.2566 - 1.57), big * .4 * math.sin(i * 1.2566 - 1.57), big * .07, INK, 0) for i in range(5))
def car(f=CORAL):  # from the side, driving to the right, 260 wide
    return line("M-60 -40 L-40 -100 H30 L62 -40", DARK, 12) + p("M-130 20 Q-134 -34 -80 -40 H60 Q126 -34 132 6 V24 Q130 32 118 32 H-118 Q-130 32 -130 20Z", f) + c(104, -8, 13, CREAM, 5) + r(-70, -20, 110, 16, MUST, 8, 4) + "".join(g(c(0, 0, 40, DARK) + c(0, 0, 18, GREY, 5), x, 34) for x in (-76, 78))
def plug(): return g(r(-15, -190, 30, 50, GREY, 6) + r(-34, -146, 68, 100, CREAM, 14) + line("M-30 -112 H30 M-30 -84 H30", INK, 5, 0) + p("M-60 -46 H60 L48 20 H-48Z", GREY) + r(-36, 20, 72, 84, GREY, 6) + line("M-32 44 L32 36 M-32 68 L32 60 M-32 92 L32 84", INK, 6, 0) + line("M0 108 V126 M-30 104 V160 H8", GREY, 13)) + star(70, 158, 62, MUST, 7, .5)
def bolt(f=MUST): return p("M20 -120 L-70 20 H-10 L-30 120 L70 -30 H8Z", f)
def note(f, turn=0): return g(r(-62, -90, 124, 180, f, 16), turn=turn)
def card(turn, f=CREAM, mark=CORAL): return g(r(-75, -110, 150, 220, f, 18) + star(0, 0, 48, mark), turn=turn)
def magnet(): return p("M-120 -120 V10 A120 120 0 0 0 120 10 V-120 H52 V10 A52 52 0 0 1 -52 10 V-120Z", CORAL) + r(-120, -140, 68, 58, GREY, 6) + r(52, -140, 68, 58, GREY, 6)
def coin(big=60, s="$"): return c(0, 0, big, MUST) + c(0, 0, big * .74, "#ffd05e", 4) + word(s, 0, big * .36, big, WOOD)
def drop(f=SKY, big=1): return g(p("M0 -60 C30 -20 42 0 42 22 A42 42 0 0 1 -42 22 C-42 0 -30 -20 0 -60Z", f), size=big)
def flame(big=1): return g(p("M0 -120 C20 -60 90 -30 84 50 C80 110 40 130 0 130 C-40 130 -84 106 -84 46 C-84 6 -54 -6 -50 -50 C-20 -40 -10 -70 0 -120Z", CORAL) + p("M4 -30 C10 10 46 20 42 66 C40 100 20 114 0 114 C-22 114 -44 98 -40 62 C-38 34 -6 20 4 -30Z", MUST, 5), size=big)
def cloud(f=CREAM): return p("M-90 50 A46 46 0 0 1 -92 -40 A60 60 0 0 1 20 -66 A52 52 0 0 1 96 -8 A34 34 0 0 1 84 50Z", f)
def sign(shape, inner, y=205):  # every rule is a road sign
    pole = r(243, y, 26, 470 - y, GREY, 6)
    face = {"diamond": g(r(-125, -125, 250, 250, MUST, 26, 9) + r(-107, -107, 214, 214, "none", 18, 5), 256, y, 45), "round": c(256, y, 168, RED, 9) + c(256, y, 124, CREAM, 6),
            "blue": r(96, y - 160, 320, 320, NAVY, 36, 9) + r(114, y - 142, 284, 284, "none", 26, 5), "green": r(60, y - 130, 392, 260, "#2f8f4e", 32, 9) + r(78, y - 112, 356, 224, "none", 22, 5), "orange": g(r(-125, -125, 250, 250, "#ff8f2e", 26, 9) + r(-107, -107, 214, 214, "none", 18, 5), 256, y, 45),
            "brown": r(60, y - 130, 392, 260, "#8a5a34", 32, 9) + r(78, y - 112, 356, 224, "none", 22, 5), "yield": p(f"M256 {y + 180} L62 {y - 140} Q56 {y - 160} 80 {y - 160} H432 Q456 {y - 160} 450 {y - 140}Z", RED, 9) + p(f"M256 {y + 104} L130 {y - 106} H382Z", CREAM, 6)}[shape]
    return pole + face + g(inner, 256, y)
def arrow(d, tip, turn, f, w=34): return line(d, f, w, 8) + g(p("M-8 -52 L62 0 L-8 52Z", f, 8), *tip, turn)
def speed(y, x=20, long=90): return line(f"M{x} {y} H{x + long}", CREAM, 14, 6)
def wheel_marks(d): return line(d, DARK, 26, 0)

I = {}
# Stunts
I["sideways-splash"] = p("M40 420 C40 250 130 130 280 120 C230 150 230 190 262 214 C330 190 380 230 380 270 C340 262 310 290 318 330 C330 390 400 410 470 420Z", SKY) + line("M96 392 C104 300 150 220 220 186 M170 396 C176 340 206 290 250 270", WHITE, 12, 0) + g(car(), 338, 380, -16, .92)
I["battering-ram"] = g(car(), 190, 330, 0, 1.15) + p("M318 236 L420 270 V350 L318 384 Q300 310 318 236Z", GREY) + star(444, 250, 58, MUST, 8, .5) + star(420, 130, 36, CREAM, 6, .5) + speed(180, 40, 110) + speed(230, 20, 70)
I["close-shave"] = g(car(TEAL), 270, 366, 0, 1.1) + g(r(-180, -26, 200, 52, CREAM, 22) + p("M20 -34 H190 Q206 0 190 34 H20Z", GREY) + line("M40 14 H176", WHITE, 8, 0) + c(-6, 0, 12, MUST, 5), 250, 170, -10) + speed(300, 20, 70)
I["flip-bombs"] = g(car(), 262, 130, 180, 1) + g(drop(), 130, 330, 0, 1) + g(drop(), 262, 390, 0, 1.25) + g(drop(), 394, 330, 0, 1) + line("M100 250 V262 M262 270 V290 M410 250 V262", CREAM, 12, 5)
I["doughnut"] = c(256, 256, 190, WOOD, 9) + p("M256 86 C360 80 430 160 426 256 C430 350 350 420 256 424 C160 430 84 350 88 256 C84 160 160 88 256 86Z", PINK) + c(256, 256, 66, WOOD, 7) + f'<circle cx="256" cy="256" r="48" fill="{INK}"/>' + "".join(g(r(-20, -7, 40, 14, [MUST, WHITE, TEAL, CORAL][i % 4], 7, 4), 256 + 124 * math.cos(i * .7), 256 + 124 * math.sin(i * .7), i * 67) for i in range(9))
I["slipstream"] = line("M30 150 H190 Q240 150 240 110 Q240 74 206 76 Q182 80 186 104 M20 240 H170 M40 420 H210 Q262 420 262 456", SKY, 24) + line("M50 330 H150", SKY, 24) + g(car(MUST), 336, 300, 0, 1.12)
I["snowball"] = c(250, 270, 176, "#eaf6ff", 9) + f'<path d="M126 330 A150 150 0 0 0 392 340 A176 176 0 0 1 126 330Z" fill="#b9dcf2"/>' + g(tyre(big=52), 162, 220, -20) + r(286, 196, 96, 34, CORAL, 14) + line("M270 340 L330 380 M196 368 L204 330", WOOD, 14) + c(90, 440, 26, "#eaf6ff") + c(430, 430, 34, "#eaf6ff") + c(440, 110, 22, "#eaf6ff")
I["bunny-hop"] = "".join(p(d, CREAM) for d in ("M200 170 C130 110 120 20 160 14 C206 10 232 90 240 160Z", "M270 160 C280 80 320 10 362 26 C396 44 366 130 310 176Z")) + p("M204 146 C170 106 158 56 168 48 C190 50 210 100 218 142Z", PINK, 0) + p("M288 150 C300 100 326 58 346 62 C350 90 324 130 304 152Z", PINK, 0) + g(car(GREEN), 256, 280, -8, 1.2) + line("M90 430 Q130 380 170 430 M220 450 Q262 396 304 450 M354 430 Q394 380 434 430", MUST, 16)
I["backfire"] = r(250, 196, 240, 120, GREY, 20) + e(250, 256, 34, 60, DARK) + g(flame(1.25), 130, 256, -90) + r(400, 176, 34, 160, DARK, 8)
# Souvenirs
I["air-freshener"] = line("M256 40 V100", CREAM, 10) + c(256, 52, 26, "none", 0) + p("M256 86 L350 206 H308 L384 306 H332 L420 412 H92 L180 306 H128 L204 206 H162Z", GREEN) + r(226, 412, 60, 56, WOOD, 8) + word("XP", 256, 372, 84, CREAM, 10)
I["spare-tire"] = g(tyre(big=190), 256, 256)
I["fuzzy-dice"] = line("M256 30 C200 90 170 110 160 200 M256 30 C320 90 340 160 350 240", CREAM, 10) + g(r(-88, -88, 176, 176, CORAL, 34) + "".join(c(x, y, 17, CREAM, 0) for x, y in ((-46, -46), (46, 46), (0, 0), (46, -46), (-46, 46))), 158, 286, -12) + g(r(-88, -88, 176, 176, TEAL, 34) + "".join(c(x, y, 17, CREAM, 0) for x, y in ((-44, -44), (44, 44), (0, 0))), 352, 340, 14)
I["bobblehead"] = r(156, 420, 200, 54, WOOD, 14) + p("M206 420 L220 320 H292 L306 420Z", CORAL) + line("M256 330 q-22 -12 0 -22 q22 -10 0 -22", GREY, 10) + e(256, 180, 150, 126, MUST) + p("M330 160 L420 180 L330 214Z", "#ff8f2e") + c(286, 146, 22, WHITE, 5) + c(292, 148, 9, INK, 0) + p("M130 110 Q256 0 382 110 Q256 80 130 110Z", TEAL) + line("M60 130 Q40 180 60 230 M452 110 Q474 150 458 190", CREAM, 12, 6)
I["racing-stripes"] = p("M120 460 L80 160 Q90 60 256 50 Q422 60 432 160 L392 460Z", CORAL, 9) + p("M196 56 L176 460 H232 L240 50Z", WHITE, 5) + p("M316 56 L336 460 H280 L272 50Z", WHITE, 5) + c(118, 160, 28, CREAM) + c(394, 160, 28, CREAM)
I["bumper-sticker"] = g(r(-210, -96, 420, 192, MUST, 24, 9) + r(-190, -76, 380, 152, "none", 14, 4) + word("BEEP", -20, 26, 84, INK) + p("M210 34 V96 H140Z", CREAM) + p("M152 -10 C130 -50 90 -20 152 32 C214 -20 174 -50 152 -10Z", RED, 5), 256, 256, -10)
I["cup-holder"] = p("M150 150 H362 L336 440 Q334 462 310 462 H202 Q178 462 176 440Z", CREAM) + p("M158 236 H354 L342 366 H170Z", CORAL) + r(130, 112, 252, 50, TEAL, 18) + line("M282 112 L310 26 H362", RED, 18) + star(256, 300, 46, MUST)
I["roof-rack"] = g(r(-150, -100, 150, 110, WOOD, 16) + line("M-108 -100 V-124 H-42 V-100 M-120 -96 V6 M-30 -96 V6", INK, 7, 0) + r(12, -70, 140, 80, TEAL, 16) + line("M50 -70 V-88 H112 V-70", INK, 7, 0) + g(e(0, 0, 150, 24, MUST) + line("M-140 0 H140", CORAL, 7, 0), 0, -140, -4), 256, 250) + line("M66 276 H446 M110 276 L90 330 M402 276 L422 330 M256 276 V330", GREY, 18) + p("M40 440 Q50 340 130 332 H382 Q462 340 472 440Z", CORAL)
I["sunroof"] = c(256, 170, 92, MUST) + "".join(g(r(-10, -156, 20, 40, MUST, 8), 256, 170, a) for a in range(-90, 91, 30)) + p("M40 440 Q60 260 160 240 H352 Q452 260 472 440Z", TEAL) + p("M150 330 L186 266 H326 L362 330Z", SKY) + p("M130 400 L150 338 H362 L382 400Z", DARK)
I["jerry-can"] = p("M110 170 L190 90 H360 Q400 90 400 130 V430 Q400 464 366 464 H144 Q110 464 110 430Z", RED, 9) + p("M120 146 L70 96 L104 62 L166 120Z", GREY) + r(226, 40, 150, 50, "none", 18, 0) + line("M226 92 V52 H366 V92", RED, 24) + line("M160 220 L350 410 M350 220 L160 410", "#9c2420", 18, 0) + g(drop(MUST), 256, 318, 0, 1.2)
I["duct-tape"] = p("M256 420 H470 L452 444 L474 464 H256Z", GREY) + c(236, 262, 202, GREY, 9) + c(236, 262, 160, "#c3cfd9", 4) + c(236, 262, 96, WOOD) + f'<circle cx="236" cy="262" r="74" fill="{INK}"/>' + line("M96 190 A160 160 0 0 1 190 108", WHITE, 14, 0)
I["fishing-magnet"] = line("M60 60 Q300 0 300 150", CREAM, 9) + g(magnet(), 300, 326, 0, 1.0) + g(star(0, 0, 40, SKY), 90, 380) + g(star(0, 0, 30, SKY), 130, 250) + line("M300 150 V200", GREY, 14) + c(300, 190, 26, GREY)
I["cool-box"] = r(76, 210, 360, 240, SKY, 28, 9) + r(56, 150, 400, 76, WHITE, 24, 9) + line("M130 150 V80 H382 V150", GREY, 20) + g("".join(g(line("M0 -72 V72 M-22 -58 L0 -38 L22 -58 M-22 58 L0 38 L22 58", WHITE, 14, 0), turn=a) for a in (0, 60, 120)), 256, 338)
I["lucky-penny"] = c(256, 256, 196, "#d9824a", 9) + c(256, 256, 158, "#f0a468", 6) + "".join(g(p("M0 -8 C-60 -50 -50 -108 -16 -104 C-4 -102 0 -90 0 -84 C0 -90 4 -102 16 -104 C50 -108 60 -50 0 -8Z", GREEN, 6), 256, 250, a) for a in (0, 90, 180, 270)) + line("M262 262 Q290 330 330 356", GREEN, 14) + line("M112 180 A164 164 0 0 1 190 106", WHITE, 12, 0)
I["hot-sauce"] = r(216, 30, 80, 60, GREEN, 12) + p("M220 90 H292 V160 Q360 190 360 260 V440 Q360 470 330 470 H182 Q152 470 152 440 V260 Q152 190 220 160Z", RED, 9) + r(152, 262, 208, 150, CREAM, 6) + g(flame(.5), 256, 338)
I["whoopee-cushion"] = p("M210 120 L190 40 H322 L302 120Z", PINK) + c(256, 286, 184, PINK, 9) + line("M210 124 Q256 140 302 124", INK, 7, 0) + word("PFFT", 256, 322, 100, CREAM, 10) + line("M140 200 A150 150 0 0 1 200 146", WHITE, 14, 0)
I["snow-globe"] = p("M110 380 H402 L440 470 H72Z", WOOD, 9) + c(256, 226, 180, "#bfe6fb", 9) + p("M104 320 Q256 250 408 320 Q360 406 256 406 Q152 406 104 320Z", WHITE, 5) + g(car(), 256, 268, 0, .72) + "".join(c(x, y, 10, WHITE, 0) for x, y in ((170, 130), (240, 90), (330, 120), (380, 200), (130, 210), (290, 160), (210, 170))) + line("M130 180 A140 140 0 0 1 180 106", WHITE, 14, 0)
I["vacuum-cleaner"] = line("M170 270 C60 230 60 90 190 90 C300 90 280 200 370 180", DARK, 34) + p("M350 130 L470 110 V250 L350 226Z", MUST) + r(90, 250, 270, 170, TEAL, 60, 9) + c(160, 420, 46, DARK) + c(300, 420, 46, DARK) + r(200, 282, 110, 40, CREAM, 16) + g(star(0, 0, 30, SKY), 420, 330) + g(star(0, 0, 22, SKY), 470, 290)
I["speed-ticket"] = g(p("M-130 -190 H130 V170 l-26 20 l-26 -20 l-26 20 l-26 -20 l-26 20 l-26 -20 l-26 20 l-26 -20 l-26 20 l-26 -20Z", CREAM, 9) + r(-130, -190, 260, 76, RED, 6) + word("FINE", 0, -134, 58, WHITE) + word("10%", 0, 10, 96, INK) + line("M-90 60 H90 M-90 104 H40", GREY, 14, 0), 256, 256, 8)
I["spare-key"] = g(c(-110, 0, 96, MUST, 9) + f'<circle cx="-126" cy="0" r="34" fill="{INK}"/>' + p("M-24 -28 H200 L224 0 L200 28 H172 V62 H140 V28 H112 V74 H74 V28 H-24Z", MUST, 8), 240, 270, 40) + g(r(-40, -26, 100, 52, CORAL, 14), 120, 250, -60)
I["garden-gnome"] = p("M256 20 L356 220 H156Z", RED, 9) + p("M146 460 Q130 300 200 280 H312 Q382 300 366 460Z", TEAL, 9) + e(256, 236, 76, 56, "#f4b896") + p("M178 244 Q170 390 256 420 Q342 390 334 244 Q300 290 256 278 Q212 290 178 244Z", WHITE) + e(256, 254, 24, 19, "#e8946f") + c(226, 224, 7, INK, 0) + c(286, 224, 7, INK, 0) + r(150, 424, 212, 34, DARK, 10)
I["cracked-windshield"] = p("M50 400 L120 130 Q128 104 156 104 H356 Q384 104 392 130 L462 400 Q256 440 50 400Z", SKY, 12) + star(280, 240, 46, WHITE, 9, .4) + line("M280 240 L180 120 M280 240 L100 280 M280 240 L190 412 M280 240 L330 414 M280 240 L424 320 M280 240 L360 120 M190 170 L160 250 L200 330 L300 350 L370 280", WHITE, 9, 0)
I["second-spare"] = g(tyre(CORAL, 128), 330, 190) + g(tyre(GREEN, 148), 196, 310) + r(118, 292, 156, 40, WHITE, 6) + r(176, 234, 40, 156, WHITE, 6) + r(176, 295, 40, 34, WHITE, 0, 0)
I["trophy"] = line("M150 120 H70 Q70 230 170 240 M362 120 H442 Q442 230 342 240", MUST, 22) + p("M140 70 H372 Q376 260 290 300 V370 H222 V300 Q136 260 140 70Z", MUST, 9) + r(156, 366, 200, 90, WOOD, 12) + p("M238 96 Q230 130 240 150 Q212 190 216 230 Q220 262 256 262 Q292 262 296 230 Q300 190 272 150 Q282 130 274 96 Q256 78 238 96Z", WHITE, 6) + line("M242 142 H270", RED, 10, 0) + r(196, 396, 120, 30, CREAM, 6, 5)
# Rules, each on a road sign
I["no-speed-limit"] = sign("round", word("100", 0, 38, 104, INK) + line("M-92 88 L92 -88", RED, 26, 6))
I["low-gravity"] = sign("diamond", c(-6, 74, 54, GREY) + c(-24, 66, 11, DARK, 0) + c(14, 88, 8, DARK, 0) + g(car(), 6, -40, -18, .68))
I["wide-load"] = sign("diamond", g(car(TEAL), 0, -20, 0, .86) + arrow("M20 88 H70", (76, 88), 0, INK, 12).replace("scale(1)", "scale(.6)") + arrow("M-20 88 H-70", (-76, 88), 180, INK, 12).replace("scale(1)", "scale(.6)"))
I["road-works"] = sign("orange", p("M-60 90 L-18 -96 H18 L60 90Z", CREAM) + p("M-46 34 L-34 -20 H34 L46 34Z", RED, 5) + r(-88, 82, 176, 30, RED, 10))
I["express-lane"] = sign("green", "".join(g(p("M-40 -76 H10 L70 0 L10 76 H-40 L20 0Z", f, 6), x, 0) for x, f in ((-104, CREAM), (-8, MUST), (88, CREAM))))
I["wild-animals"] = sign("diamond", c(0, 34, 70, CORAL) + "".join(line(d, CORAL, 18) for d in ("M-60 50 L-100 80", "M60 50 L100 80", "M-50 -4 L-84 -44", "M50 -4 L84 -44")) + g(p("M-34 10 A34 34 0 1 1 20 -26 L-6 -8Z", CORAL, 6), -84, -56, -30) + g(p("M34 10 A34 34 0 1 0 -20 -26 L6 -8Z", CORAL, 6), 84, -56, 30) + "".join(c(x, 10, 17, WHITE, 5) + c(x, 12, 7, INK, 0) for x in (-26, 26)))
I["free-parking"] = sign("blue", word("P", 0, 96, 260, WHITE))
I["passengers"] = sign("blue", "".join(c(x, y - 38, 32, f, 6) + p(f"M{x-48} {y+72} Q{x-48} {y+2} {x} {y+2} Q{x+48} {y+2} {x+48} {y+72}Z", f, 6) for x, y, f in ((-78, -4, MUST), (78, -4, CORAL), (0, 34, CREAM))))
I["slippery-road"] = sign("diamond", g(car(), 0, -30, -12, .8) + line("M-80 100 Q-50 50 -20 80 T40 70 M-10 120 Q20 80 50 100 T100 70", INK, 14, 0))
I["dead-end"] = sign("blue", line("M0 130 V-40", WHITE, 60, 6) + r(-104, -108, 208, 68, RED, 8))
I["toll-road"] = r(60, 210, 120, 250, CORAL, 14, 9) + r(80, 240, 80, 80, SKY, 10) + p("M40 210 L60 150 H180 L200 210Z", MUST, 9) + g(r(0, -22, 320, 44, WHITE, 12, 8) + "".join(p(f"M{x} -20 H{x+34} L{x+14} 20 H{x-20}Z", RED, 0) for x in (50, 130, 210, 280)), 160, 350, -24) + g(coin(74), 380, 400)
I["scenic-route"] = sign("brown", c(76, -44, 34, MUST, 6) + p("M-160 94 L-70 -70 L-6 40 L40 -20 L150 94Z", GREEN, 6) + p("M-94 -26 L-70 -70 L-44 -26 L-68 -10Z", WHITE, 5) + line("M-20 92 Q10 60 -10 40", CREAM, 14, 0))
# The shop
I["shop-bumper"] = line("M120 330 V240 M392 330 V240", DARK, 30) + p("M30 300 Q40 240 110 236 H402 Q472 240 482 300 V340 Q470 392 402 396 H110 Q40 392 30 340Z", GREY, 9) + r(150, 280, 212, 72, WHITE, 10) + word("OUCH", 256, 338, 58, INK) + line("M66 292 Q74 270 116 268", WHITE, 14, 0) + star(256, 150, 70, MUST) + c(100, 318, 14, DARK, 0) + c(412, 318, 14, DARK, 0)
I["shop-spark-plugs"] = g(plug(), 236, 256, 28, 1.12)
I["shop-fuel-pump"] = r(90, 60, 230, 400, RED, 28, 9) + r(124, 100, 162, 110, CREAM, 12) + g(bolt(), 206, 330, 0, .75) + r(66, 440, 278, 34, DARK, 10) + line("M320 300 H370 V380 Q372 420 410 420 Q446 420 446 380 V170 L396 110", DARK, 20) + p("M376 90 L420 84 L456 150 L430 176Z", GREY)
I["shop-nozzle"] = g(r(-210, -44, 170, 88, GREEN, 16) + r(-50, -62, 76, 124, MUST, 12) + p("M26 -50 L110 -84 V84 L26 50Z", GREY), 230, 270, -8) + line("M376 230 L470 170 M384 256 H484 M376 284 L470 350", SKY, 20)
I["shop-bull-bar"] = line("M80 210 Q256 170 432 210 V350 Q256 400 80 350Z", GREY, 32, 9) + line("M176 190 V376 M336 190 V376", GREY, 28, 8) + line("M84 280 H428", GREY, 24, 8) + p("M80 206 C20 190 10 110 50 60 C60 120 90 140 130 150Z", CREAM) + p("M432 206 C492 190 502 110 462 60 C452 120 422 140 382 150Z", CREAM)
I["shop-stunt-school"] = p("M40 450 H472 V400 C380 390 330 330 300 250 L250 262 C220 360 130 400 40 410Z", WOOD, 9) + g(car(), 300, 150, -30, .9) + p("M256 330 L256 330", INK, 0) + star(110, 170, 50, MUST) + star(440, 300, 34, MUST)
I["shop-engine"] = r(120, 190, 250, 220, GREY, 22, 9) + r(150, 130, 190, 70, CORAL, 14) + line("M190 130 V90 H300 V130", GREY, 20) + r(60, 240, 64, 120, DARK, 10) + c(400, 300, 70, DARK) + c(400, 300, 32, MUST) + line("M160 250 H300 M160 296 H300 M160 342 H300", DARK, 14, 0) + r(140, 410, 210, 40, DARK, 10)
I["shop-magnet"] = g(magnet(), 256, 300, 0, 1.45) + line("M90 60 L112 20 M256 80 V30 M420 60 L398 20", MUST, 16)
I["shop-guidebook"] = g(p("M-150 -190 H130 Q150 -190 150 -170 V190 H-150Z", TEAL, 9) + r(-150, 150, 300, 40, CREAM, 6) + r(-150, -190, 44, 344, NAVY, 6) + word("GO!", 24, -90, 82, MUST, 8) + g(p("M0 80 C-60 0 -70 -30 -70 -50 A70 70 0 0 1 70 -50 C70 -30 60 0 0 80Z", CORAL) + c(0, -48, 26, CREAM, 5), 24, 46), 256, 256, 8)
I["shop-horseshoe"] = p("M96 90 C40 250 80 460 256 460 C432 460 472 250 416 90 L330 110 C370 230 350 370 256 370 C162 370 142 230 182 110Z", GREY, 9) + "".join(c(x, y, 13, INK, 0) for x, y in ((118, 200), (126, 300), (180, 390), (332, 390), (386, 300), (394, 200))) + star(256, 220, 60, MUST)
I["shop-piggy-bank"] = r(140, 360, 60, 96, PINK, 16) + r(310, 360, 60, 96, PINK, 16) + e(250, 290, 190, 136, PINK, 9) + p("M130 190 L120 100 L206 160Z", PINK) + e(436, 300, 38, 50, "#ff7da5") + c(428, 288, 8, INK, 0) + c(428, 316, 8, INK, 0) + c(350, 246, 12, INK, 0) + r(206, 166, 96, 18, INK, 8, 0) + g(coin(58), 254, 90) + line("M62 280 q-34 -20 -10 -44", PINK, 14)
I["shop-toolbox"] = line("M170 200 V120 H342 V200", DARK, 26) + g(r(-16, -130, 32, 160, GREY, 8) + p("M-46 -190 V-130 Q0 -90 46 -130 V-190 L16 -164 H-16Z", GREY), 110, 220, -24) + r(50, 200, 412, 100, RED, 18, 9) + r(66, 290, 380, 164, "#b52d29", 16, 9) + r(216, 270, 80, 56, MUST, 10)
I["shop-spare-cards"] = g(card(-24, SKY, WHITE), 160, 270, 0, 1.25) + g(card(0, MUST, WHITE), 256, 240, 0, 1.25) + g(card(24), 352, 270, 0, 1.25)
I["shop-bin"] = g(card(18), 300, 150, 0, .8) + g(card(-20, MUST, WHITE), 210, 150, 0, .8) + p("M110 220 H402 L372 450 Q370 470 350 470 H162 Q142 470 140 450Z", GREY, 9) + r(84, 196, 344, 50, DARK, 16, 9) + line("M196 290 L206 420 M256 290 V420 M316 290 L306 420", DARK, 16, 0)
I["shop-head-start"] = line("M190 150 V80 H322 V150", DARK, 24) + r(60, 150, 392, 290, WOOD, 36, 9) + r(120, 150, 34, 290, MUST, 4) + r(358, 150, 34, 290, MUST, 4) + p("M296 230 A80 80 0 1 0 316 350 A66 66 0 0 1 296 230Z", CREAM) + star(310, 270, 24, CREAM, w=5)
I["shop-breakdown"] = r(150, 380, 212, 70, DARK, 16, 9) + p("M170 380 V260 A86 86 0 0 1 342 260 V380Z", "#ff8f2e", 9) + line("M210 340 V262 A46 46 0 0 1 240 222", WHITE, 14, 0) + line("M256 130 V60 M130 180 L80 130 M382 180 L432 130 M100 290 H40 M412 290 H472", MUST, 22)
I["shop-tuning"] = g(p("M-40 -190 V-120 L0 -96 L40 -120 V-190 A84 84 0 0 1 44 -36 V130 A44 44 0 0 1 -44 130 V-36 A84 84 0 0 1 -40 -190Z", GREY, 9) + f'<circle cx="0" cy="130" r="18" fill="{INK}"/>', 250, 270, 38, 1.05) + star(120, 130, 54, MUST) + star(400, 390, 40, CORAL)
# The small tune-ups wear the same pictures as the shop
I["tune-damage"], I["tune-health"], I["tune-area"] = I["shop-spark-plugs"], I["shop-bumper"], I["shop-nozzle"]
I["tune-rate"] = p("M120 230 H330 L300 440 H150Z", MUST, 9) + line("M120 270 Q50 270 60 340 Q66 392 136 380", MUST, 20) + p("M300 280 L440 130 L464 152 L324 330Z", GREY) + r(186, 180, 80, 54, DARK, 10) + g(drop(DARK), 446, 250, 0, .9)

LOOK = f"""<defs><filter id="s" x="-20%" y="-20%" width="140%" height="140%" color-interpolation-filters="sRGB">
<feGaussianBlur in="SourceAlpha" stdDeviation="9" result="soft"/>
<feSpecularLighting in="soft" surfaceScale="5" specularConstant=".55" specularExponent="16" lighting-color="#fff" result="shine"><feDistantLight azimuth="235" elevation="48"/></feSpecularLighting>
<feComposite in="shine" in2="SourceAlpha" operator="in" result="shine"/>
<feComposite in="SourceGraphic" in2="shine" operator="arithmetic" k1="0" k2="1" k3=".5" k4="0" result="lit"/>
<feMorphology in="SourceAlpha" operator="dilate" radius="7" result="d"/><feFlood flood-color="{INK}"/><feComposite in2="d" operator="in" result="ink"/>
<feMorphology in="SourceAlpha" operator="dilate" radius="14" result="w"/><feFlood flood-color="#fff"/><feComposite in2="w" operator="in" result="white"/>
<feMerge><feMergeNode in="white"/><feMergeNode in="ink"/><feMergeNode in="lit"/></feMerge></filter></defs>"""

if __name__ == "__main__":
    font = (art / "screens/fonts/BowlbyOne-Regular.ttf").as_uri()
    page = f'<style>@font-face{{font-family:Sign;src:url("{font}")}}body{{margin:0;background:transparent}}svg{{display:block}}</style>' + "".join(f'<svg id="{n}" width="512" height="512" viewBox="0 0 512 512">{LOOK}<g filter="url(#s)"><g transform="translate(25.6 25.6) scale(.9)">{x}</g></g></svg>' for n, x in I.items())
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); (t / "a.html").write_text(page, encoding="utf-8")
        (t / "a.js").write_text("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:512,height:512}});await p.goto('file://'+__dirname+'/a.html');await p.evaluate(()=>document.fonts.ready);for(const n of " + json.dumps(list(I)) + ")await p.locator('#'+n).screenshot({path:__dirname+'/'+n+'.png',omitBackground:true});await b.close()})()")
        subprocess.run(["node", t / "a.js"], check=True)
        wide = 11; all_ = Image.new("RGB", (wide * 170, -(-len(I) // wide) * 170), "#fbeed0")
        for i, n in enumerate(I):
            im = Image.open(t / f"{n}.png").convert("RGBA"); im.save(here / f"{n}.png", optimize=True)
            im.resize((256, 256), Image.LANCZOS).save(art / f"screens/img/icons/{n}.png", optimize=True)
            s = im.resize((160, 160), Image.LANCZOS); all_.paste(s, (i % wide * 170 + 5, i // wide * 170 + 5), s)
        all_.save(here / "overview.png", optimize=True)
    print(len(I), "stickers")
