"""The game's own songs: two for the coast, Redwater, the dam, the ship, the corn field, the airport and the ski valley, the moon's second,
and one for the menus. They can stand in for every song from Flow Music, and none of them uses a note, a sound or a file of those.

  python recorded.py                       once: fetches the recorded instruments
  WORKERS=4 python own_songs.py            all of them, or: battle_own ship_b_own title_own"""
import sys
from own_band import *

A_BAR = ". . . . . . . ."


def song(name, form, chords, a, a2, b, c, **k):
    """a2: how the first part ends the second time, its last two bars."""
    bars = [q.strip() for q in a.split("|")]
    return lambda: Live(name, form, dict(zip("ABC", chords)), dict(A=(a, " | ".join(bars[:6] + [q.strip() for q in a2.split("|")])), B=(b,), **({"C": (c,)} if c else {})), **k)


def soli(p, ev, who, level, pan, style="horn", voices=1, **k):
    """A tune and the same player's second voice under it."""
    return [p.part(ev, who, level, pan, style=style, **k)] + [p.part(p.below(ev, j + 1), who, level - 3.5 - j, pan + .25 * (-1) ** j, style=style, **k) for j in range(voices)]


BAND = {}

# ---------------------------------------------------------------- the coast: a surf band, and the tide comes in on the beat
BAND["battle_own"] = (song("battle_own", "A A B C A B", ("em g em em g c am b7", "c d g em c d b7 b7", "em em em7 em7 c d b7 b7"),
    "e5! . e5 d5 . b4 . g4 | a4 . b4 - - - . . | e5! . e5 d5 . b4 . d5 | e5~ - - - - - . . | g5! . g5 e5 . d5 . b4 | c5 . e5 - - d5 c5 . | a4 . c5 . e5 . c5 . | b4 - d#5 - f#5 - . .",
    "a4 . c5 . e5 . g5 . | f#5 - d#5 - b4! b4 . .",
    "e5~ - - - - - g5 - | f#5~ - - - - - a5 - | b5~ - - a5 - - g5 - | e5~ - - - - - - - | g5~ - - - - - e5 - | a5~ - - - - - f#5 - | b5~ - - - a5 - f#5 - | d#5 - f#5 - a5 - b5 -",
    "e4! . e4 g4 . a4 b4! . | . . . . . . . . | e4! . e4 g4 . b4 d5! . | . . . . . . . . | c5 - e5 - g5 - e5 - | d5 - f#5 - a5 - f#5 - | b4,b4 b4,b4 d#5,d#5 d#5,d#5 f#5,f#5 f#5,f#5 a5,a5 a5,a5 | b5! - - - . . . ."), (
    lambda p: [p.low([(0, "1", .5), (.5, "1", .4), (1.5, "1", .5), (2, "5", .5), (2.5, "5", .4), (3, "8", .4), (3.5, "a", .5)], "pick", 2), p.comp([(q * .5, .2, .8 if q in (0, 3, 6) else .5) for q in range(8)], "muted", -5, .35, (1, 4)),
               p.drums(p.beat("9.....6.8.......", "r...r...r...r...", "7.5.7.5.7.5.7.5.", ghost=False, crash=False, ride_in=""), -2), p.part(p.say(["e5,d5 b4 g4 a4,b4 - . . .", "b4,d5 e5 g5 e5,d5 b4 - . ."]), "organ", -4, -.3, .5)],
    lambda p: [p.drums(p.beat("9...9.5.9.5.9...", "....9..5.5..9...", "7.5.7.5.7.5.7.5."), 1), p.comp([(0, .9, .85), (1.5, .45, .7), (2.5, .45, .75), (3.5, .4, .6)], "clean", -3, .5, (1, 6), amp_=1.1, wet=.5), p.perc("....8.......8...", "clap", -9, -.4, .5)],
    lambda p: [p.part(p.lead(), "clean", 1, -.12, .6, "guitar", amp_=1.7, eq=((3000, -5, .8), (700, 3, .8))), p.part(p.lead("B"), "tenor", -3, .3, .45, "horn"), p.part(p.lead("A", "C", up=-12), "crunch", -6, .15, .4, "guitar", amp_=1.2)],
    lambda p: [p.part([dict(b=e["b"] + q * .25, n=e["n"] + (12 if e["n"] < 76 else 0), len=.24, v=.8 if q % 2 == 0 else .62) for e in p.lead("A", "B") for q in range(max(1, round(e["len"] / .96 * 4)))], "clean", 0, .45, .55, amp_=1.5),
               p.stabs([(.5, .3, .8), (1.5, .3, .8), (2.5, .3, .8), (3.5, .3, .8)], "rock", -3, -.5, (64, 67, 71)), p.perc("5757575757575757", "maracas", -8, .7), p.perc("....9.......9.9.", "tamb", -6, -.6)],
    lambda p: p.menace(("trombone", "horns"), low="dist", extra="timpani")))

BAND["battle_b_own"] = (song("battle_b_own", "A A B C A B", ("g em c d g em am d7", "c c g g am am d7 d7", "g g g g c c d7 d7"),
    "d5! . d5 b4 . d5 e5 - | d5 . b4 . g4 - . . | e5! . e5 c5 . e5 g5 - | f#5 . d5 . a4 - . . | b4! . d5 g5 . b5 a5 - | g5 . e5 . b4 - . . | c5 - e5 - a5 - g5 - | f#5 - e5 - d5 - . .",
    "c5 - e5 - a5 - b5 - | a5 - f#5 - d5! d5 . .",
    "g5~ - - - - e5 c5 - | e5 - g5 - c6 - g5 - | b5~ - - - - g5 d5 - | g5 - d5 - b4 - . . | c5~ - - - - e5 a5 - | g5 - e5 - c5 - a4 - | d5 . d5 . f#5 . f#5 . | a5 . a5 . c6! - - -",
    "g4! b4 d5 . g5! . . . | . . . . . . . . | g4! b4 d5 . b5! . . . | . . . . . . . . | c5 e5 g5 . e5 g5 c6 . | g5 e5 c5 . e5 c5 g4 . | a4 d5 f#5 . d5 f#5 a5 . | c6 - a5 - f#5 - d5 -"), (
    lambda p: [p.low([(0, "1", .9), (1, "3", .9), (2, "5", .9), (3, "6", .9)], "bass", 2), p.comp([(.5, .2, .7), (1.5, .2, .8), (2.5, .2, .7), (3.5, .2, .8)], "clean", -4, .4, (2, 6)),
               p.drums(p.beat("9.......8.......", "r...r...r...r...", "7.5.7.5.7.5.7.5.", ghost=False, crash=False, ride_in=""), -2), p.part(p.say(["g5 . d5 . b4,d5 g5 . .", "b5,a5 g5 . d5 g5! - . ."]), "organ", -4, -.3), p.perc("..h.l.h...h.l.hh", {"h": "bongoh", "l": "bongol"}, -6, -.45)],
    lambda p: [p.drums(p.beat("9..5..9.9..5....", "....9.......9..5", "7.5.7.5.7.5.7.o."), 1), p.stabs([(0, .4, .8), (.75, .2, .6), (1.5, .4, .8), (2.5, .2, .6), (3, .4, .8)], "organ", -4, -.4, (62, 67, 71)), p.perc("....9.9.....9...", "clap", -5, .3, .5), p.perc("..8...8...8...8.", "tamb", -8, .6)],
    lambda p: [*soli(p, p.lead("A", "C"), "tenor", 1, -.1, "horn", 1), p.part(p.lead("B"), "alto", 1, .05, .5, "horn"), p.part(p.lead("B", up=-12), "clean", -5, .35, .5, "guitar", amp_=1.4)],
    lambda p: [p.stabs([(0, .25, .9), (1.5, .25, .8), (2, .25, .7), (3.5, .4, .9)], "brass", 0, -.45, (62, 67, 71, 74)), p.roll((0, 2, 1, 2, 3, 2, 1, 2), "piano", -2, .5, (67, 71, 74, 79), .5, d=.3), p.perc("7.579.577.579.57", "shaker", -7, .7), p.perc("9...9...9...9.9.", "cow", -9, .3)],
    lambda p: p.menace(("bari", "trombone"), ((0, 0, .4), (.5, 0, .4), (1.5, 0, .4), (2, 1, 1.7)), thump=((0, 1), (1, .5), (2, .95), (3, .6)))))

# ---------------------------------------------------------------- Redwater: E with an F above it, which sounds like dust and noon
BAND["redwater_own"] = (song("redwater_own", "A A B C A B", ("em em f em am g f em", "am am em em f g em em", "e5 e5 e5 e5 am g f e5"),
    "b4! - - e5 - - f5 e5 | b4~ - - - - - . . | a4! - - c5 - - f5 - | e5~ - - - - - . . | c5! - - e5 - - a5 g5 | g5 - - d5 - - b4 - | a4 - c5 - f5 - a5 - | g5 f5 e5~ - - - . .",
    "c5 - f5 - a5 - c6 - | b5! - - - e5 - . .",
    "e5~ - - - a5 - - - | c6~ - - - b5 - a5 - | g5~ - - - b5 - - - | e5~ - - - - - - - | f5~ - - - a5 - - - | g5~ - - - b5 - - - | e5~ - - - g5 - f5 - | e5~ - - - - - b4 -",
    "e4! . e4,e4 e4 . f4 e4! . | . . . . . . . . | e4! . e4,e4 e4 . g4 b4! . | . . . . . . . . | a4 - e5 - c5 - e5 - | g4 - d5 - b4 - d5 - | f4 - c5 - a4 - c5 - | b4 - e5 - f5 - e5 -", scale=SCALE_F), (
    lambda p: [p.low([(0, "1", .5), (.5, "1", .25), (.75, "1", .25), (1, "5", .5), (2, "1", .5), (2.5, "1", .25), (2.75, "1", .25), (3, "5", .5)], "pick", 2), p.perc("9.679.679.679.67", "blockl", -7, .4), p.comp([(0, .9, .7), (1, .2, .5), (1.5, .2, .5), (2, .9, .7), (3, .2, .5), (3.5, .2, .5)], "nylon", -1, -.35, (1, 6)),
               p.drums(p.beat("9.......8.......", "r.......r.....r.", "................", ghost=False, crash=False, ride_in="", fills=False), -3), p.part(p.say(["e5 - b5 - a5 b5 - -", "b5 - e5 - f5 e5 - -"]), "whistle", -3, .2, .9, "wind", far=True)],
    lambda p: [p.drums(p.beat("9...9...9...9...", "..5.9.55..5.9.55", "7.......7.......", on="ride"), 1), p.comp([(0, .9, .85), (1, .4, .6), (1.5, .4, .7), (2, .9, .85), (3, .4, .6), (3.5, .4, .7)], "twelve", -3, .5, (1, 6)), p.perc("....9.......9...", "tamb", -7, -.5), p.comp([(0, 3.8, .8)], "clean", -6, -.5, (0, 4), amp_=1.6, wet=.8, let=.5)],
    lambda p: [*soli(p, p.lead("A", "C"), "trumpet", 1, -.12, "horn", 1, far=True, wet=.3), p.part(p.lead("B"), "whistle", -1, .15, .6, "voice", far=True), p.part(p.lead("B", up=-12), "choir", -1, -.1, .5, far=True), p.part(p.lead("A", up=-12), "clean", -5, .3, .6, "guitar", amp_=1.7)],
    lambda p: [p.roll((0, 1, 2, 3, 2, 1, 2, 1), "nylon", 0, .45, (64, 67, 71, 76)), p.drone("strings", -1, (59, 64, 67, 71)), p.perc("9.66966696669669", "cast", -6, -.6), p.stabs([(0, .25, .9), (1.5, .25, .8), (3, .5, .9)], "brass", -2, -.4, (59, 64, 67))],
    lambda p: p.menace(("trombone", "horns"), ((0, 0, .9), (1, 0, .4), (1.5, 0, .4), (2, 1, 1.7)), extra="bells") + [p.drone("choir", -3, (52, 59, 64), far=True)]))

BAND["redwater_b_own"] = (song("redwater_b_own", "A A B C A B", ("em f em f am em f em", "c g f em c g f em", "em em f f am am f em"),
    "e5! . . b4 . . e5 - | f5 - e5 - c5 - a4 - | b4! . . g4 . . b4 - | c5 - a4 - f4 - . . | a4! . . c5 . . e5 - | g5 - e5 - b4 - g4 - | a4 c5 f5 a5 - f5 c5 a4 | b4 - - - e5! - . .",
    "c6 - a5 - f5 - c5 - | e5 - b4 - e4! - . .",
    "e5~ - - - - - g5 - | d5~ - - - - - b4 - | c5~ - - - - - f5 - | e5~ - - - - - - - | g5~ - - - - - e5 - | b5~ - - - - - g5 - | a5~ - - - f5 - c5 - | b4 - e5 - g5 - b5 -",
    "b4! b4 . e5 . b4 e5! . | . . . . . . . . | c5! c5 . f5 . c5 f5! . | . . . . . . . . | a4 c5 e5 a5 - e5 c5 - | c5 e5 a5 c6 - a5 e5 - | f5 a5 c6 - a5 - f5 - | e5! - - - . . . .", scale=SCALE_F), (
    lambda p: [p.low([(0, "1", 1.4), (1.5, "1", .4), (2, "5", .9), (3, "1", .4), (3.5, "a", .4)], "upright", 2), p.perc("9..6..9.9..6..9.", "blockh", -8, .4), p.roll((0, None, 2, 1, None, 2, 1, None), "marimba", -3, -.35, (55, 59, 64), .5),
               p.drums(p.beat("9.....7.........", "........r.......", "5...5...5...5...", on="shaker", ghost=False, crash=False, ride_in="", fills=False), -2), p.part(p.say(["e4,f4 e4 . b3 e4 - . .", "a4,g4 f4 . e4 f4 - . ."]), "clean", -3, .2, .8, "guitar", amp_=1.5)],
    lambda p: [p.drums(p.beat("9.....7.9.....5.", "....5...9.....5.", "7...5...7...5...", on="ride"), 1), p.comp([(0, 1.4, .85), (1.5, .4, .7), (2, 1.4, .8), (3.5, .4, .6)], "clean", -3, .5, (1, 5), amp_=1.8, wet=.6), p.perc("h.hLh.hLh.hLhLhL", {"h": "congal", "l": "congah"}, -5, -.45)],
    lambda p: [p.part(p.lead("A", "C"), "mute", 1, -.15, .5, "horn"), p.part(p.lead("A", "C", up=-12), "clean", -2, .2, .6, "guitar", amp_=1.8), *soli(p, p.lead("B"), "trumpet", 1, .05, "horn", 1, far=True, wet=.35)],
    lambda p: [p.roll((3, 2, 1, 2, 0, 1, 2, 1), "xylo", -3, .45, (71, 76, 79, 83), .25), p.comp([(0, .2, .9), (.75, .2, .7), (1.5, .2, .9), (2.25, .2, .7), (3, .2, .9)], "nylon", 0, -.5, (2, 6)), p.perc("8.8.9.8.8.8.9.99", "clap", -6, .2, .5), p.drone("accordion", -2, (59, 64, 67))],
    lambda p: p.menace(("trombone", "bari"), ((0, 0, 1.3), (1.5, 0, .4), (2, 1, 1.8)), thump=((0, 1), (1.5, .7), (2, .9), (3.5, .6)), extra="bells")))

# ---------------------------------------------------------------- the dam: a spy in a tuxedo, and then a court orchestra that owns a drum kit
BAND["dam_own"] = (song("dam_own", "A A B C A B", ("em em am b7 em em am b7", "c d g em am am b7 b7", "em em em em c c b7 b7"),
    "e4! - g4 - b4 - d#5 - | e5 - - b4 - - . . | a4! - c5 - e5 - g5 - | f#5 - - d#5 - - . . | e5! - d#5 - e5 - g5 - | b5 - - g5 - - e5 - | c5 - a5 - g5 - e5 - | d#5 - f#5 - b4 - . .",
    "c6 - a5 - e5 - c5 - | b4! - . b4 b4! - . .",
    "g5~ - - - e5 - c5 - | a5~ - - - f#5 - d5 - | b5~ - - - - - d5 - | g5~ - - - - - - - | e5 - - c5 - - a4 - | c5 - - e5 - - a5 - | f#5~ - - - d#5 - - - | b5 - a5 - f#5 - d#5 -",
    "e5! . . e5 . . e5! . | . . . . . . . . | g5! . . g5 . . g5! . | . . . . . . . . | e5 g5 c5 e5 g4 c5 e4 g4 | c5 e5 g5 c6 - g5 e5 - | d#5 f#5 b4 d#5 f#4 b4 d#4 f#4 | b4 d#5 f#5 a5 b5! - . .", kit=JAZZ, swing=.08), (
    lambda p: [p.low([(0, "1", .9), (1, "3", .9), (2, "5", .9), (3, "a", .9)], "upright", 2), p.comp([(1, .15, .7), (1.5, .15, .5), (3, .15, .7), (3.5, .15, .5)], "jazz", -4, .35, (2, 6)), p.drums(p.beat("7.......6.......", "r.......r.......", "7...7.5.7...7.5.", on="ride", ghost=False, crash=False, ride_in="", fills=False), -2),
               p.part(p.say(["b5 - g5 - e5 - d#5 -", "e5 - g5 - b5 - d6 -"]), "vibes", -3, -.3, .7, far=True), p.roll((0, None, None, 1, None, None, 2, None), "vibes", -6, -.4, (59, 64, 67), .5, d=1)],
    lambda p: [p.drums(p.beat("9.....6.9.......", "....9..5....9..5", "8...8.5.8...8.5.", on="ride"), 1), p.stabs([(0, .25, .9), (1.5, .25, .8), (3.5, .4, .9)], "brass", -2, -.45, (59, 64, 67, 71)), p.comp([(0, .3, .8), (.5, .2, .5), (1.5, .3, .8), (2.5, .2, .6), (3, .3, .7)], "clean", -4, .5, (1, 5), amp_=1.6)],
    lambda p: [p.part(p.lead("A", "C"), "bari", 1, -.1, .35, "horn"), p.part(p.lead("A", "C", up=-12), "clean", -2, .2, .6, "guitar", amp_=1.8), *soli(p, p.lead("B"), "alto", 1, 0, "horn", 2), p.part(p.lead("B"), "strings", -1, .2, .5)],
    lambda p: [p.stabs([(0, .2, 1), (.5, .2, .7), (1.5, .3, .9), (2.5, .2, .7), (3, .5, 1)], "trumpet", 0, .4, (67, 71, 76)), p.drone("tremolo", -1, (64, 67, 71, 76)), p.perc("9..9..9...9.9...", "claves", -9, .6), p.perc("h.LLh.LLh.LLh.LL", {"h": "bongoh", "l": "bongol"}, -6, -.6)],
    lambda p: p.menace(("trombone", "horns"), ((0, 0, .4), (1, 0, .4), (1.5, 0, .4), (2, 1, 1.8)), thump=((0, 1), (.5, .5), (2, .95), (3, .7)))))

BAND["dam_b_own"] = (song("dam_b_own", "A A B C A B", ("em b7 em am d g c b7", "g d em bm7 c g am b7", "em em b7 b7 am am b7 b7"),
    "e5! f#5 g5 e5 b5 - g5 - | f#5 g5 a5 f#5 b4 - d#5 - | e5! f#5 g5 a5 b5 - e5 - | c6 b5 a5 g5 a5 - e5 - | f#5! g5 a5 f#5 d5 - f#5 - | g5 a5 b5 g5 d5 - b4 - | c5 d5 e5 c5 g5 - e5 - | f#5 e5 d#5 f#5 b4 - . .",
    "c5 e5 g5 c6 - g5 e5 - | f#5 - a5 - b5! - . .",
    "b5~ - - - a5 g5 - - | a5~ - - - f#5 d5 - - | g5~ - - - f#5 e5 - - | f#5~ - - - d5 b4 - - | e5 - g5 - c6 - b5 - | d5 - g5 - b5 - g5 - | c5 - e5 - a5 - g5 - | f#5~ - - - d#5 - - -",
    "e5! b4 e5 g5 b5! . . . | . . . . . . . . | d#5! b4 d#5 f#5 a5! . . . | . . . . . . . . | c6 - a5 - e5 - c5 - | a4 - c5 - e5 - a5 - | f#5 - d#5 - b4 - d#5 - | f#5 g5 a5 b5 c6 - b5 -"), (
    lambda p: [p.low([(0, "1", .9), (1, "5", .9), (2, "8", .9), (3, "5", .5), (3.5, "a", .5)], "bass", 2), p.roll((0, 1, 2, 3, 2, 1, 2, 1), "harpsi", -2, .35, (59, 64, 67, 71), .5), p.part([e for q in range(0, 192, 4) for e in ([] if p.hold(p.form[q // 32], q % 32 // 4) else [dict(b=q, n=root(p.chord(q)) + 12, len=.5, v=.8), dict(b=q + 2, n=root(p.chord(q)) + 12, len=.5, v=.6)])], "pizz", -2, -.3),
               p.drums(p.beat("9.......8.......", "................", "5...5...5...5...", ghost=False, crash=False, ride_in="", fills=False), -3), p.part(p.say(["b5,a5 g5,f#5 e5 . b4 - . .", "a5,b5 c6,b5 a5 . f#5 - . ."]), "harpsi", -2, -.2)],
    lambda p: [p.drums(p.beat("9.....5.9.9.....", "....9..5....9...", "7.5.7.5.7.5.7.5."), 1), p.stabs([(0, .4, .85), (1, .3, .6), (1.5, .3, .8), (2.5, .3, .6), (3, .4, .8)], "strings", -2, -.4, (59, 64, 67, 71)), p.perc("....8.......8...", "tamb", -8, .5), p.comp([(0, 1.9, .8), (2, 1.9, .75)], "crunch", -6, .5, (1, 4), amp_=1.6)],
    lambda p: [p.part(p.lead("A", "C"), "harpsi", 0, -.2, .3), p.part(p.lead("A", "C"), "violin", 0, .15, .5, "fiddle"), *soli(p, p.lead("B"), "oboe", 0, -.1, "wind", 1), p.part(p.lead("B"), "strings", 0, .2, .5), p.part(p.lead("B", up=-12), "cello", -3, .3, .4, "fiddle")],
    lambda p: [p.roll((0, 1, 2, 3, 1, 2, 3, 2), "violin", 0, .45, (67, 71, 76, 79), .25, glue=True), p.part(p.below(p.lead("A"), 2), "recorder", -3, -.5, .4, "wind"), p.stabs([(0, .4, .9), (1.5, .4, .8), (2, .9, .9)], "trumpet", -2, -.4, (67, 71, 76)), p.part([dict(b=4 * b + q, n=47, len=1, v=v) for b in range(3, 48, 4) for q, v in ((2, .6), (2.5, .7), (3, .8), (3.25, .8), (3.5, .9), (3.75, .9))], "timpani", -4, 0, .4)],
    lambda p: p.menace(("trombone", "horns"), ((0, 0, 1.3), (1.5, 0, .4), (2, 1, 1.7)), low="muted") + [p.part([dict(b=4 * b, n=root(p.chord(4 * b)) + 12, len=3.8, v=.8) for b in range(48) if not p.hold(p.form[b // 8], b % 8)], (0, 19), -4, 0, .5, far=True)]))

# ---------------------------------------------------------------- the ship: the pool band at noon, the ballroom at midnight
BAND["ship_own"] = (song("ship_own", "A A B C A B", ("g c d7 g g c d7 g", "em bm7 c g am g c d7", "g g c c d7 d7 g d7"),
    "d5! . g5 . b5 . g5 - | e5 g5 . e5 c5 - . . | f#5! . a5 . c6 . a5 - | g5 b5 . g5 d5 - . . | d5! . g5 . b5 . g5 - | e5 g5 . c6 g5 - e5 - | f#5 . a5 f#5 . d5 f#5 . | g5! . g5 . g5! - . .",
    "c6 . a5 f#5 . d5 a5 . | g5! . d5 . g4! - . .",
    "g5 - - e5 - - b4 - | f#5 - - d5 - - b4 - | e5 - - c5 - - g4 - | d5~ - - - - - . . | c5 - - e5 - - a5 - | g5 - - b5 - - d5 - | e5 - g5 - c6 - e5 - | d5 - f#5 - a5 - c6 -",
    "b5! b5 . b5 g5 . d5 . | . . . . . . . . | c6! c6 . c6 g5 . e5 . | . . . . . . . . | a5 f#5 . d5 a5 f#5 . d5 | c6 a5 . f#5 c6 a5 . f#5 | b5 g5 . d5 g5 b5 . g5 | a5 - f#5 - d5 - . ."), (
    lambda p: [p.low([(0, "1", 1.3), (1.5, "5", .9), (2.5, "8", .4), (3, "5", .5), (3.5, "a", .4)], "bass", 2), p.comp([(.5, .3, .7), (1, .2, .5), (1.5, .3, .8), (2.5, .3, .7), (3, .2, .5), (3.5, .3, .8)], "ukulele", -2, .4, (2, 6)), p.perc("h.Ll.hL.h.Ll.hLL", {"h": "congal", "l": "congah"}, -3, -.4), p.perc("7353735373537353", "shaker", -9, .6),
               p.drums(p.beat("9.....6.9.....6.", "...r..r....r.r..", "................", ghost=False, crash=False, ride_in="", fills=False), -3), p.part(p.say(["d5 g5 b5 . g5 d5 . .", "e5 g5 c6 . g5 e5 . ."]), "marimba", -2, -.2, .4)],
    lambda p: [p.drums(p.beat("9..5..9.9..5..9.", "....9.......9.6.", "..8...8...8...8.", on="hat"), 1), p.stabs([(.5, .3, .7), (1.5, .3, .85), (2.5, .3, .7), (3.5, .3, .85)], "organ", -4, -.45, (62, 67, 71)), p.comp([(0, .3, .8), (.75, .2, .5), (1.5, .3, .8), (2.5, .3, .6), (3, .3, .7), (3.5, .2, .5)], "clean", -4, .5, (2, 6)), p.perc("9..9..9...9.9...", "claves", -10, .6)],
    lambda p: [p.part(p.lead(), "steeldrum", 1, -.1, .45, let=.3), p.part(p.below(p.lead()), "steeldrum", -3, .25, .45, let=.3), p.part(p.lead("B"), "trumpet", -1, .1, .5, "horn"), p.part(p.lead("A", "C", up=-12), "nylon", -4, .3, .3)],
    lambda p: [p.stabs([(0, .3, .9), (1.5, .3, .9), (3, .4, .9)], "brass", 0, -.45, (62, 67, 71, 74)), p.roll((3, 1, 2, 0, 2, 1, 3, 2), "marimba", -2, .5, (67, 71, 74, 79)), p.perc("h.hLh.hLh.hLhLLL", {"h": "timbl", "l": "timbh"}, -6, .3), p.perc("9.6.9.6.9.6.9.66", "cow", -9, -.3)],
    lambda p: p.menace(("trombone", "horns"), ((0, 0, 1.3), (1.5, 0, .4), (2, 1, 1.8)), thump=((0, 1), (1.5, .7), (2, .9), (3.5, .6)))))

BAND["ship_b_own"] = (song("ship_b_own", "A A B C A B", ("em am b7 em em am b7 em", "am d7 gmaj7 cmaj7 am b7 em em", "em em am am b7 b7 em b7"),
    "b4! . e5 . . g5 . f#5 | e5 . c5 . a4 - . . | b4! . d#5 . . f#5 . a5 | g5 . e5 . b4 - . . | b4! . e5 . . g5 . b5 | c6 . a5 . e5 - . . | d#5 f#5 . a5 . f#5 d#5 . | e5! . e5 . e5! - . .",
    "b5 a5 . f#5 . d#5 b4 . | e5! . b4 . e5! - . .",
    "c5 - e5 - a5~ - - - | f#5 - a5 - c6~ - - - | b5~ - - - - - g5 - | e5~ - - - - - - - | c5 - e5 - a5~ - - - | b5 - a5 - f#5 - d#5 - | e5~ - - - g5 - - - | b5 - g5 - e5 - . .",
    "e5! . e5 . e5! . g5 . | . . . . . . . . | e5! . e5 . a5! . c6 . | . . . . . . . . | f#5 . d#5 . b4 . d#5 . | a5 . f#5 . d#5 . f#5 . | g5 b5 . g5 e5 . b4 . | d#5 - f#5 - a5 - . ."), (
    lambda p: [p.low([(0, "1", .9), (1.5, "5", .9), (3, "8", .9)], "upright", 2.5), p.roll((0, 2, None, 1, 3, None, 2, 1), "piano", -2, .35, (64, 67, 71, 76), .5, d=.4), p.perc("h.Lh..LLh.Lh..LL", {"h": "congal", "l": "congah"}, -3, -.45), p.perc("9..9..9...9.9...", "claves", -9, .6), p.perc("8...5.5.8...5.5.", "guiro", -9, .3),
               p.drums(p.beat("9.....7.........", "................", "................", ghost=False, crash=False, ride_in="", fills=False), -5), p.part(p.say(["e5 . g5 . b5 - . .", "a5 . e5 . c5 - . ."]), "mute", -2, -.1, .4, "horn")],
    lambda p: [p.drums(p.beat("9.....6.9..6....", "....5.......9...", "8.5.8.55.8.58.5.", on="cow", ride_in=""), 0), p.stabs([(0, .3, .8), (.5, .3, .6), (1.5, .4, .9), (2.5, .4, .7), (3.5, .4, .9)], "trombone", -2, -.4, (55, 59, 64)), p.perc("hhLhhLhLhhLhhLLL", {"h": "timbl", "l": "timbh"}, -5, .4)],
    lambda p: [*soli(p, p.lead("A", "C"), "trumpet", 1, -.1, "horn", 2), *soli(p, p.lead("B"), "alto", 1, .1, "horn", 1), p.part(p.lead("B", up=-12), "trombone", -3, -.25, .4, "horn")],
    lambda p: [p.stabs([(.5, .2, .9), (1, .3, .8), (2, .2, .8), (2.5, .3, .9), (3.5, .3, 1)], "trumpet", 0, .45, (67, 71, 76, 79)), p.roll((0, 1, 2, 3, 2, 1, 3, 1), "piano", -1, -.45, (76, 79, 83, 88), .25), p.perc("9.9.9.9.9.9.9.99", "maracas", -8, .7), p.perc("....L.......L.h.", {"h": "agogol", "l": "agogoh"}, -9, -.6)],
    lambda p: p.menace(("bari", "trombone"), ((0, 0, .4), (.5, 0, .4), (1.5, 0, .9), (3, 1, .9)), thump=((0, 1), (1.5, .7), (2.5, .6), (3, .9)))))

# ---------------------------------------------------------------- the corn field: a barn dance, and what the barn does after dark
BAND["corn_own"] = (song("corn_own", "A A B C A B", ("g g c g g em d7 g", "c g am d7 c g d7 g", "g g d7 d7 c c d7 d7"),
    "b5! g5 d5 g5 b5 - a5,b5 a5 | g5 d5 b4 d5 g5 - . . | e5! g5 c6 g5 e5 - g5,a5 g5 | d5 b4 g4 b4 d5 - . . | b5! g5 d5 g5 b5 - a5,b5 a5 | g5 e5 b4 e5 g5 - . . | f#5 a5 c6 a5 f#5 d5 a4 d5 | g5! - b4 - g4! - . .",
    "a5 c6 a5 f#5 d5 f#5 a5 c6 | b5! - g5 - g5! - . .",
    "e5~ - - - g5 - c6 - | b5~ - - - g5 - d5 - | c5~ - - - e5 - a5 - | f#5~ - - - d5 - . . | e5 - g5 - c6~ - - - | b5 - g5 - d5~ - - - | c5 d5 e5 f#5 a5 - f#5 - | g5~ - - - d5 - b4 -",
    "g4! . b4 . d5 . g5! . | . . . . . . . . | f#4! . a4 . c5 . f#5! . | . . . . . . . . | e5,g5 c6 g5 e5 e5,g5 c6 g5 e5 | c5,e5 g5 e5 c5 c5,e5 g5 e5 c5 | d5,f#5 a5 f#5 d5 d5,f#5 a5 f#5 d5 | c6 a5 f#5 d5 c5 a4 f#4 d4"), (
    lambda p: [p.low([(0, "1", .8), (2, "5", .8), (3.5, "a", .4)], "upright", 2), p.roll((0, 2, 3, 1, 2, 3, 0, 3), "banjo", -1, .35, (62, 67, 71, 74), .5, let=.25), p.comp([(1, .12, .9), (3, .12, .9)], "mandolin", -3, -.4, (2, 6), up=12), p.perc("7.5.7.557.5.7.55", "cabasa", -9, .6),
               p.drums(p.beat("9.......8.......", "....r.......r...", "................", ghost=False, crash=False, ride_in="", fills=False), -4), p.part(p.say(["d5,e5 g5 b5 . g5,e5 d5 . .", "c5,d5 f#5 a5 . f#5,d5 c5 . ."]), "banjo", 0, 0, .3)],
    lambda p: [p.drums(p.beat("9.......9.......", "5.5755.55.5755.7", "................", ride_in=""), 0, kit=BRUSH), p.comp([(0, .4, .7), (1, .4, .9), (1.5, .3, .5), (2, .4, .7), (3, .4, .9), (3.5, .3, .5)], "steel", -2, .5, (1, 6)), p.perc("....9.......9...", "clap", -6, -.3, .5), p.perc("..8...8...8...8.", "tamb", -9, .3)],
    lambda p: [p.part(p.lead(), "fiddle", 1, .1, .4, "fiddle"), p.part(p.below(p.lead("B", "C")), "fiddle", -3, .35, .4, "fiddle"), p.part(p.lead("A"), "mandolin", -4, -.3, .3), p.part(p.lead("B", up=-12), "harmonica", -2, -.25, .4, "harp")],
    lambda p: [p.roll((0, 2, 3, 1, 3, 2, 0, 3, 1, 2, 3, 0, 2, 3, 1, 3), "banjo", 1, .45, (67, 71, 74, 79), .25, let=.15), p.roll((0, 1, 2, 1, 0, 1, 2, 1), "fiddle", -3, -.5, (62, 67, 71), .25), p.stabs([(.5, .25, .8), (1.5, .25, .8), (2.5, .25, .8), (3.5, .25, .8)], "honky", -2, -.35, (62, 67, 71)), p.perc("9.6.9.669.6.9.66", "cow", -10, .6)],
    lambda p: p.menace(("trombone", "horns"), ((0, 0, .8), (1, 0, .4), (2, 1, 1.8)), thump=((0, 1), (1, .5), (2, .9), (3, .6)))))

BAND["corn_b_own"] = (song("corn_b_own", "A A B C A B", ("em em em em am am em b7", "c c g g am am b7 b7", "em em em em am am b7 b7"),
    "e5! - . g5/ . e5 d5 - | b4 - - . . . b4 d5 | e5! - . g5/ . e5 d5 - | b4 - - . . . g4 b4 | c5! - . e5 . c5 a4 - | g5/ - e5 - c5 - a4 - | b4 - . e5 . d5 b4 - | f#4 - a4 - b4! - . .",
    "g5/ - . e5 . d5 b4 - | d#5 - f#5 - b4! - . .",
    "g5/~ - - - - - e5 - | c5 - e5 - g5 - - - | d5/~ - - - - - b4 - | g4 - b4 - d5 - - - | e5/~ - - - - - c5 - | a4 - c5 - e5 - a5 - | f#5~ - - - - - d#5 - | b4 - d#5 - f#5 - a5 -",
    "e4! . . e4 g4 . e4! . | . . . . . . . . | e4! . . e4 b4 . g4! . | . . . . . . . . | a4 - c5 - e5 - c5 - | a5 - g5 - e5 - c5 - | b4 - d#5 - f#5 - d#5 - | a5 - f#5 - d#5 - b4 -", swing=.14), (
    lambda p: [p.low([(0, "1", .9), (1, "1", .4), (1.5, "3", .4), (2, "5", .9), (3, "1", .4), (3.5, "a", .4)], "upright", 2), p.comp([(0, .3, .8), (.5, .2, .4), (1.5, .3, .7), (2, .3, .6), (2.5, .2, .4), (3.5, .3, .6)], "steel", -2, .35, (0, 4)), p.drums(p.beat("9.......9.......", "....r.......r...", "................", ghost=False, crash=False, ride_in="", fills=False), -1),
               p.perc("....9.......9...", "clap", -6, -.35, .5), p.part(p.say(["b4,d5 e5 . d5 b4 g4 e4 .", "e5,g5 a5 . g5 e5 d5 b4 ."]), "banjo", -1, -.15, .3)],
    lambda p: [p.drums(p.beat("9.....6.9.......", "....9.......9..5", "8...6...8...6...", on="hat"), 1), p.comp([(0, .9, .9), (1.5, .4, .7), (2, .9, .8), (3.5, .4, .7)], "crunch", -3, .5, (0, 3), amp_=2.0), p.perc("..7...7...7...7.", "tamb", -8, -.6)],
    lambda p: [p.part(p.lead(), "harmonica", 1, -.1, .45, "harp"), p.part(p.lead("A", "C", up=-12), "clean", -2, .25, .5, "guitar", amp_=2.2), p.part(p.lead("B", up=-12), "fiddle", -2, .3, .4, "fiddle")],
    lambda p: [p.stabs([(.5, .3, .8), (1, .3, .6), (1.5, .3, .9), (2.5, .3, .8), (3, .3, .6), (3.5, .3, .9)], "honky", 0, -.4, (64, 67, 71)), p.part(p.below(p.lead("A", "B"), 1), "harmonica", -2, .5, .4, "harp"), p.roll((0, 2, 1, 3), "banjo", -1, .45, (64, 67, 71, 76), .5, let=.2), p.perc("9...9...9...9...", "floor", -8, 0, .3)],
    lambda p: p.menace(("tuba", "trombone"), ((0, 0, 1.3), (1.5, 0, .4), (2, 1, 1.8)), low="dist")))

# ---------------------------------------------------------------- the airport: the lounge, and then everybody's gate is the last one
BAND["airport_own"] = (song("airport_own", "A A B C A B", ("gmaj7 em7 am7 d7 gmaj7 em7 am7 d7", "cmaj7 d7 bm7 em7 cmaj7 d7 gmaj7 d7", "em7 em7 am7 am7 d7 d7 gmaj7 d7"),
    "f#5! - - d5 - - b4 - | d5 - - b4 - - g4 - | e5! - - c5 - - g4 - | c5~ - - - - - . . | b5! - - f#5 - - d5 - | g5 - - d5 - - b4 - | c5 - e5 - g5 - b5 - | a5~ - - f#5 - - . .",
    "e5 - g5 - c6 - b5 - | a5 - f#5 - d5 - . .",
    "e5~ - - - g5 - b5 - | a5~ - - - f#5 - c5 - | d5~ - - - f#5 - a5 - | g5~ - - - - - - - | b5 - g5 - e5 - g5 - | c6 - a5 - f#5 - a5 - | b5~ - - - - - f#5 - | a5~ - - - f#5 - - -",
    "g5! . e5 . d5 . b4! . | . . . . . . . . | g5! . e5 . c5 . a4! . | . . . . . . . . | f#5 - - a5 - - c6 - | a5 - - f#5 - - d5 - | b4 - d5 - f#5 - b5 - | a5 - f#5 - c5 - . .", kit=BRUSH), (
    lambda p: [p.low([(0, "1", 1.4), (1.5, "5", .4), (2, "5", 1.4), (3.5, "1", .4)], "upright", 2), p.comp([(0, .6, .7), (.75, .5, .55), (1.5, .8, .75), (2.5, .5, .6), (3.25, .6, .65)], "nylon", 0, .35, (2, 6), gap=.004), p.perc("6.46.46.6.46.464", "rim", -7, -.3), p.perc("7353735373537353", "shaker", -10, .5),
               p.drums(p.beat("7.....5.7.....5.", "................", "................", ghost=False, crash=False, ride_in="", fills=False), -4), p.part(p.say(["g5 - b5 - d6 - . .", "c6 - a5 - e5 - . ."]), "vibes", -2, -.2, .7, far=True)],
    lambda p: [p.drums(p.beat("9.....6.9.....6.", "...5..7...5.7...", "8.5.8.5.8.5.8.5.", on="ride"), 0, kit=JAZZ), p.stabs([(0, 1.3, .7), (1.5, .9, .6), (3, .8, .7)], "ep", -2, -.4, (59, 62, 66, 69)), p.perc("h..Lh..Lh..Lh.LL", {"h": "congal", "l": "congah"}, -5, .45)],
    lambda p: [p.part(p.lead("A", "C"), "flute", 1, -.1, .5, "wind"), p.part(p.lead("A", "C", up=-12), "vibes", -2, .3, .5), p.part(p.lead("B"), "ooh", 1, .05, .5), p.part(p.lead("B"), "flute", -2, -.2, .5, "wind"), p.part(p.below(p.lead("B")), "ooh", -2, .3, .5)],
    lambda p: [p.drone("strings", 0, (62, 66, 71, 74)), p.roll((0, 1, 2, 3, 2, 3, 1, 2), "vibes", -2, .5, (71, 74, 78, 81), .25, d=.5), p.stabs([(.5, .25, .7), (1.5, .3, .8), (3, .3, .7)], "mute", -2, -.4, (67, 71, 74)), p.perc("..7...7...7...77", "tri", -12, .7)],
    lambda p: p.menace(("trombone", "horns"), ((0, 0, .5), (.75, 0, .4), (1.5, 1, .4), (2, 1, 1.7)), thump=((0, 1), (.75, .6), (2, .95), (3, .6)))))

BAND["airport_b_own"] = (song("airport_b_own", "A A B C A B", ("am7 d7 gmaj7 cmaj7 am7 b7 em7 em7", "cmaj7 bm7 am7 gmaj7 cmaj7 bm7 am7 d7", "em7 em7 am7 am7 b7 b7 em7 b7"),
    "e5! . c5 . e5 . g5 . | f#5 . d5 . a4 - . . | f#5! . d5 . f#5 . a5 . | g5 . e5 . b4 - . . | e5! . c5 . e5 . a5 . | b5 . a5 . f#5 . d#5 . | e5 - g5 - b5 - g5 - | e5! - - - . . . .",
    "g5 - b5 - d6 - b5 - | e5! e5 . e5 . e5! . .",
    "b5~ - - - g5 - e5 - | a5~ - - - f#5 - d5 - | g5~ - - - e5 - c5 - | f#5~ - - - d5 - b4 - | e5 - g5 - b5 - g5 - | d5 - f#5 - a5 - f#5 - | c5 - e5 - g5 - e5 - | f#5 - a5 - c6 - a5 -",
    "b4! e5 . g5 . b5! . . | . . . . . . . . | c5! e5 . a5 . c6! . . | . . . . . . . . | a5 . f#5 . d#5 . f#5 . | b5 . a5 . f#5 . a5 . | g5 . e5 . b4 . e5 . | d#5 - f#5 - b4 - . ."), (
    lambda p: [p.low([(0, "1", .7), (.75, "1", .25), (1, "5", .9), (2, "5", .7), (2.75, "5", .25), (3, "1", .9)], "bass", 2), p.comp([(0, .2, .8), (.5, .2, .6), (1.25, .2, .8), (1.75, .2, .6), (2.25, .2, .8), (3, .2, .7), (3.5, .2, .6)], "nylon", 0, .35, (2, 6), gap=.003), p.perc("9557955795579557", "shaker", -7, .6), p.perc("L.h.LL.h.L.h.L.h", {"h": "agogol", "l": "agogoh"}, -10, -.5),
               p.drums(p.beat("7..57..57..57..5", "................", "................", ghost=False, crash=False, ride_in="", fills=False), -3), p.part(p.say(["e5 g5 b5 . g5 b5 . .", "c6 a5 e5 . a5 c6 . ."]), "flute", -3, -.2, .5, "wind")],
    lambda p: [p.drums(p.beat("9..59..59..59..5", "..5..9..5..9..59", "8.5.8.5.8.5.8.o."), 0), p.stabs([(0, .25, .8), (.75, .25, .7), (1.5, .4, .85), (2.5, .25, .7), (3.25, .25, .8)], "ep", -2, -.4, (59, 62, 66, 69)), p.perc("..L.....L...L.hh", {"h": "floor", "l": "low"}, -4, 0), p.perc("9.669.669.669.66", "tamb", -8, .5)],
    lambda p: [p.part(p.lead("A", "C"), "ooh", 1, -.15, .4), p.part(p.below(p.lead("A", "C")), "ooh", -1, .2, .4), p.part(p.lead("A", "C"), "flute", -2, .1, .4, "wind"), *soli(p, p.lead("B"), "trombone", 1, 0, "horn", 1, hold=.95)],
    lambda p: [p.stabs([(0, .25, .9), (1.25, .25, .8), (2.5, .25, .9), (3.5, .3, .9)], "trumpet", 0, -.45, (67, 71, 74, 78)), p.roll((0, 2, 1, 3, 2, 0, 3, 1), "piano", -2, .5, (71, 74, 79, 83), .25), p.perc("h.hhL.hhh.hhL.LL", {"h": "timbl", "l": "timbh"}, -7, .3), p.perc("8.5.8.558.5.8.55", "guirol", -11, -.6)],
    lambda p: p.menace(("bari", "trombone"), ((0, 0, .4), (.75, 0, .4), (1.5, 0, .4), (2, 1, 1.8)), thump=((0, .7), (1, 1), (2, .7), (3, 1)))))

# ---------------------------------------------------------------- the ski valley: the hut at lunch, and the way down
BAND["ski_own"] = (song("ski_own", "A A B C A B", ("g g d7 d7 d7 d7 g g", "c c g g am d7 g d7", "g g g g c g d7 d7"),
    "d5! . g5 . b5 a5 g5 . | d5 . b4 . d5 - . . | c5! . f#5 . a5 g5 f#5 . | d5 . c5 . a4 - . . | f#5! . a5 . c6 b5 a5 . | f#5 . d5 . f#5 - . . | g5 a5 b5 . a5 g5 d5 . | b4 . d5 . g5! - . .",
    "b5 . g5 . d5 b4 d5 . | g5! . d5 . g4! - . .",
    "e5 - g5 - c6~ - - - | g5 - e5 - g5~ - - - | d5 - g5 - b5~ - - - | g5 - d5 - b4~ - - - | c5 - e5 - a5 - g5 - | f#5 - a5 - c6 - a5 - | b5~ - - - g5 - - - | a5 - f#5 - d5 - c5 -",
    "b5! d5 b5 d5 b5! . . . | . . . . . . . . | b5! g5 b5 g5 b5! . . . | . . . . . . . . | c6 . g5 . e5 . g5 . | b5 . g5 . d5 . g5 . | a5 f#5 d5 f#5 a5 f#5 d5 f#5 | c6 - a5 - f#5 - d5 -"), (
    lambda p: [p.low([(0, "1", .5), (1, "5", .5), (2, "1", .5), (3, "5", .5)], "tuba", 2), p.stabs([(.5, .2, .8), (1.5, .2, .8), (2.5, .2, .8), (3.5, .2, .8)], "accordion", -2, .35, (62, 67, 71)), p.perc("7.5.7.5.7.5.7.55", "sleigh", -11, -.5),
               p.drums(p.beat("9.......9.......", "..r...r...r...r.", "................", ghost=False, crash=False, ride_in="", fills=False), -3), p.part(p.say(["g4 - b4 - d5 - g5 -", "g5 - d5 - b4 - g4 -"]), "horns", -1, 0, .7, "horn", far=True)],
    lambda p: [p.drums(p.beat("9...5...9...5...", "..7...7...7...77", "8...8...8...8...", on="hat"), 0), p.comp([(.5, .2, .8), (1.5, .2, .8), (2.5, .2, .8), (3.5, .2, .8)], "steel", -2, .5, (2, 6)), p.perc("..8...8...8...8.", "clap", -6, -.4, .4), p.perc("9...9...9...9...", "cow", -12, .6)],
    lambda p: [p.part(p.lead(), "accordion", 1, -.1, .35), p.part(p.below(p.lead()), "accordion", -3, .15, .35), p.part(p.lead("A", "C"), "clarinet", -2, .3, .4, "wind"), *soli(p, p.lead("B"), "trumpet", -1, -.2, "horn", 1)],
    lambda p: [p.roll((3, 2, 1, 2, 3, 2, 1, 0), "clarinet", 0, .45, (67, 71, 74, 79), .25), p.part(p.lead("A", up=12), "piccolo", -4, -.45, .4, "wind"), p.part(p.lead("A", "B"), "glock", -4, .2, .5), p.stabs([(0, .25, .9), (1.5, .25, .7), (2, .25, .9), (3.5, .25, .8)], "brass", -1, -.35, (62, 67, 71))],
    lambda p: p.menace(("tuba", "trombone"), ((0, 0, .8), (1, 0, .4), (2, 1, 1.8)), thump=((0, 1), (1, .5), (2, .9), (3, .6)))))

BAND["ski_b_own"] = (song("ski_b_own", "A A B C A B", ("em d c b7 em d c b7", "g d em bm7 c g am b7", "em em em em am am b7 b7"),
    "e5! e5 . b4 e5 . g5 - | f#5 f#5 . d5 f#5 . a5 - | g5 g5 . e5 g5 . c6 - | b5 - a5 f#5 d#5 - . . | e5! e5 . b4 e5 . g5 - | a5 a5 . f#5 d5 . f#5 - | g5 - e5 - c5 - e5 - | d#5 - f#5 - b4! - . .",
    "c6 - g5 - e5 - g5 - | f#5 - a5 - b5! - . .",
    "d5~ - - - g5 - b5 - | a5~ - - - f#5 - d5 - | b4~ - - - e5 - g5 - | f#5~ - - - - - d5 - | e5~ - - - g5 - c6 - | b5~ - - - g5 - d5 - | c5 - e5 - a5 - c6 - | b5~ - - - f#5 - d#5 -",
    "b5! b5 b5 . g5! . e5 . | . . . . . . . . | b5! b5 b5 . e5! . g5 . | . . . . . . . . | a5 - e5 - c5 - e5 - | c6 - a5 - e5 - a5 - | f#5 - b4 - d#5 - f#5 - | a5 - f#5 - d#5 - b4 -"), (
    lambda p: [p.low([(0, "1", .4), (.5, "1", .2), (.75, "1", .2), (1, "1", .4), (1.5, "5", .2), (1.75, "5", .2), (2, "8", .4), (2.5, "5", .2), (2.75, "5", .2), (3, "1", .4), (3.5, "a", .4)], "pick", 2), p.perc("9.669.669.669.66", "sleigh", -8, .5), p.roll((0, 1, 2, 1), "pizz", -2, -.3, (59, 64, 67), .5),
               p.drums(p.beat("9.......9.......", "................", "5.335.335.335.33", on="shaker", ghost=False, crash=False, ride_in="", fills=False), -3), p.part(p.say(["b5 - g5 - e5 - . .", "e5 - g5 - b5 - . ."]), "glock", -4, .2, .8, far=True)],
    lambda p: [p.drums(p.beat("9...9...9...9...", "..557.55..557.57", "7...7...7...7...", on="hat"), 1), p.stabs([(0, .25, .9), (.5, .2, .5), (.75, .2, .6), (1, .25, .8), (2, .25, .9), (2.5, .2, .5), (2.75, .2, .6), (3, .25, .8)], "strings", -2, -.4, (59, 64, 67, 71)), p.comp([(0, .9, .8), (1.5, .4, .7), (2, .9, .8), (3.5, .4, .7)], "crunch", -5, .5, (0, 4), amp_=1.8)],
    lambda p: [p.part(p.lead(), "horns", 1, -.15, .5, "horn"), p.part(p.lead(), "glock", -6, .25, .6), p.part(p.lead("B"), "strings", 0, .2, .5), p.part(p.lead("A", "C"), "trumpet", -1, .1, .4, "horn")],
    lambda p: [p.roll((0, 1, 2, 3, 2, 3, 1, 2), "violin", 0, .45, (67, 71, 76, 79), .25), p.part(p.below(p.lead("A", "B"), 1), "piccolo", -4, -.5, .4, "wind"), p.part(p.lead("B", up=12), "celesta", -4, .1, .6), p.stabs([(0, .3, 1), (1.5, .3, .8), (3, .5, .9)], "trombone", -1, -.3, (55, 59, 64))],
    lambda p: p.menace(("trombone", "horns"), ((0, 0, .9), (1, 0, .4), (1.5, 0, .4), (2, 1, 1.7)), thump=((0, 1), (.75, .5), (1, .7), (2, .95), (3, .7))) + [p.part([dict(b=4 * b + q, n=76, len=.2, v=.7) for b in range(48) for q in range(4) if not p.hold(p.form[b // 8], b % 8)], KIT, -8, .5, .4)]))

# ---------------------------------------------------------------- the moon, second song: a disco without much gravity
BAND["moon_b_own"] = (song("moon_b_own", "A A B C A B", ("em7 am7 d7 gmaj7 cmaj7 am7 b7 b7", "cmaj7 d7 bm7 em7 cmaj7 d7 em7 em7", "em7 em7 am7 am7 cmaj7 cmaj7 b7 b7"),
    "b4! . e5 . g5~ - - - | - - e5 . c5 . a4 - | c5! . f#5 . a5~ - - - | - - f#5 . d5 . b4 - | e5! . g5 . b5~ - - - | a5 - g5 - e5 - c5 - | d#5~ - - - f#5 - - - | a5 - f#5 - d#5 - . .",
    "f#5~ - - - a5 - - - | b5 - a5 - f#5 - . .",
    "g5~ - - - - - b5 - | a5~ - - - - - c6 - | a5~ - - - f#5 - d5 - | g5~ - - - - - - - | e5 - g5 - b5 - e5 - | f#5 - a5 - c6 - f#5 - | b5~ - - - - - g5 - | e5~ - - - - - - -",
    "e5! . . e5 . . g5! . | . . . . . . . . | a5! . . a5 . . c6! . | . . . . . . . . | b5 g5 e5 g5 b5 g5 e5 g5 | c6 g5 e5 g5 c6 g5 e5 g5 | a5 f#5 d#5 f#5 a5 f#5 d#5 f#5 | b5! - - - . . . ."), (
    lambda p: [p.low([(0, "1", .4), (.5, "8", .3), (1, "1", .4), (1.5, "8", .3), (2, "1", .4), (2.5, "8", .3), (3, "5", .4), (3.5, "8", .3)], "bass", 2), p.drums(p.beat("9...9...9...9...", "................", "..6...6...6...6.", ghost=False, crash=False, ride_in="", fills=False), -2), p.stabs([(0, 1.4, .7), (1.5, 2.2, .6)], "ep", -2, -.35, (59, 62, 67, 71)),
               p.part(p.say(["b5,g5 e5,g5 b5,d6 b5,g5 e5 - . .", "c6,a5 e5,a5 c6,e6 c6,a5 e5 - . ."]), "vibes", -3, .3, .9, far=True)],
    lambda p: [p.drums(p.beat("9...9...9...9...", "....9.......9...", "7.o.7.o.7.o.7.o.", on="hat", ride_in=""), 1), p.comp([(0, .12, .7), (.5, .12, .5), (.75, .12, .8), (1.5, .12, .8), (1.75, .12, .5), (2.5, .12, .7), (2.75, .12, .8), (3.25, .12, .6), (3.5, .12, .8)], "funk", -2, .5, (2, 6), gap=.003), p.perc("....9.......9...", "clap", -4, -.3, .6), p.drone("slow", -3, (59, 62, 67))],
    lambda p: [p.part(p.lead("A", "C"), "saw", 0, -.1, .5, "saw", bright=-1400), p.part(p.lead("A", "C"), "vibes", -2, .25, .5), p.part(p.lead("B"), "strings", 2, .05, .5), p.part(p.lead("B", up=-12), "strings", -1, -.2, .5), p.part(p.lead("B"), "choir", -2, .2, .6, far=True)],
    lambda p: [p.roll((0, 1, 2, 3, 2, 1, 2, 3), "kalimba", 0, .5, (71, 74, 79, 83), .25, far=True), p.stabs([(0, .3, .9), (.75, .25, .8), (1.5, .3, .9), (3, .25, .8), (3.5, .3, .9)], "brass", -1, -.4, (62, 67, 71, 74)), p.perc("h..Lh.hLh..Lh.LL", {"h": "congal", "l": "congah"}, -4, -.6), p.perc("7577757775777577", "shaker", -9, .7)],
    lambda p: p.menace(("trombone", "horns"), ((0, 0, 1.4), (1.5, 0, .4), (2, 1, 1.9)), low="dist") + [p.drone("space", -4, (52, 59, 64), far=True)]))

# ---------------------------------------------------------------- the menus: nobody's in a hurry yet
TITLE = song("title_own", "A A B A", ("g bm7 c d g em am d7", "c d bm7 em c g am d7"),
    "d5! - . b4 d5 - g5 - | f#5 - - d5 - - . . | e5! - . c5 e5 - g5 - | a5 - - f#5 - - . . | b5! - . g5 a5 - g5 - | e5 - - g5 - - . . | c5 - e5 - a5 - g5 - | f#5~ - - - d5 - . .",
    "e5 - g5 - c6 - a5 - | a5 - f#5 - d5 - . .",
    "g5~ - - - e5 - g5 - | a5~ - - - f#5 - a5 - | b5 - - a5 - - f#5 - | g5~ - - - - - - - | e5 - g5 - c6~ - - - | b5 - g5 - d5~ - - - | c5 - e5 - g5 - e5 - | d5 - f#5 - a5 - c6 -", None, bpm=128)


def title():
    """Starts light and grows: who sings changes with every part."""
    p = TITLE()
    at = lambda ev, *parts: [e for e in ev if int(e["b"] // 32) in parts]
    l = p.lead()
    parts = [p.low([(0, "1", 1.3), (1.5, "1", .4), (2, "5", .9), (3, "8", .4), (3.5, "a", .4)], "bass", 5), p.comp([(0, .4, .75), (.5, .2, .5), (1, .2, .8), (1.75, .2, .5), (2.5, .3, .7), (3, .2, .8), (3.5, .2, .5)], "ukulele", -1, .4, (2, 6)),
             p.comp([(0, .9, .7), (1, .4, .8), (1.5, .4, .5), (2, .9, .7), (3, .4, .8), (3.5, .4, .5)], "steel", -4, -.4, (1, 6)),
             p.drums([e for e in p.beat("9.....5.9..5....", "....8.......8..4", "7.5.7.5.7.5.7.5.") if e["b"] >= 32] + [dict(b=b * 4 + q, on=w, v=v) for b in range(8) for q, w, v in ((0, "kick", .7), (1, "rim", .6), (2, "kick", .6), (3, "rim", .6))], 1), p.perc("7353735373537353", "shaker", -9, .6),
             p.perc("h..Lh..Lh..Lh.LL", {"h": "bongol", "l": "bongoh"}, -7, -.5),
             p.part(at(l, 0, 1, 3), "whistle", 3, -.1, .5, "wind"), p.part([{**e, "n": e["n"] - 12} for e in at(l, 1, 3)], "clean", -1, .2, .5, "guitar", amp_=1.2), p.part(at(l, 2), "tenor", 3, -.05, .45, "horn"), p.part(p.below(at(l, 2, 3)), "ooh", -1, .25, .5), p.part(at(l, 3), "trumpet", -3, .1, .5, "horn"),
             p.stabs([(0, 1.4, .6), (1.5, .4, .7), (2.5, 1.2, .6)], "organ", -5, -.3, (62, 67, 71), letters="B"), p.part(at([dict(b=4 * b + q, n=x, len=.45, v=.6) for b in range(32) for q, x in zip((0, .5, 1, 1.5, 2, 2.5, 3, 3.5), (top(p.chord(4 * b), 3) + [top(p.chord(4 * b), 1)[0] + 7 - 7]) * 2)], 2, 3), "marimba", -5, .5, .4)]
    return {"title_own": bus(p.s, parts, -19.0)}


register(BAND)
TRACKS["title_own"] = title

if __name__ == "__main__":
    if sys.argv[1:] == ["look"]:
        for n, (piece, _) in BAND.items(): print(n, check_tune(piece()))
        print("title_own", check_tune(TITLE()))
    else: main()
