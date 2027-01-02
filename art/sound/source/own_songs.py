"""The game's own songs: two for the coast, Redwater, the dam, the ship, the corn field, the airport and the ski valley, the moon's second,
and one for the menus. They can stand in for every song from Flow Music, and none of them uses a note, a sound or a file of those.

  python recorded.py                       once: fetches the recorded instruments
  WORKERS=4 python own_songs.py            all of them, or: battle_own ship_b_own title_own"""
import sys
from own_band import *
from places_band import cluck, moo, cuckoo, yodel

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
    "e4! . e4 g4 . a4 b4! . | . . . . . . . . | e4! . e4 g4 . b4 d5! . | . . . . . . . . | c5 - e5 - g5 - e5 - | d5 - f#5 - a5 - f#5 - | b4,b4 b4,b4 d#5,d#5 d#5,d#5 f#5,f#5 f#5,f#5 a5,a5 a5,a5 | b5! - - - . . . .", launch=True), (
    lambda p: [p.low([(0, "1", .5), (.5, "1", .3), (1.5, "1", .5), (2, "5", .5), (2.5, "5", .3), (3, "8", .4), (3.5, "a", .5)], "pick", 2, turn=[(0, "1", .5), (.5, "1", .3), (1.5, "3", .4), (2, "5", .4), (2.5, "6", .4), (3, "8", .4), (3.5, "5", .4)], soft=[(0, "1", .4), (3, "5", .3), (3.5, "a", .4)]), p.comp([(q * .5, .2, .8 if q in (0, 3, 6) else .5) for q in range(8)], "muted", -5, .35, (1, 4)),
               p.drums(p.beat("9.....6.8.......", "....r.......r...", "7...5...7...5...", ghost=False, crash=False, ride_in="", fills=False), -4), p.part(p.say(["e4,d4 b3/ - . g4,f#4 e4 . .", "b3,d4 e4/ - . g4,a4 b4 . ."]), "clean", 2, -.2, .5, "guitar", amp_=1.3)],
    lambda p: [p.drums(p.beat("9...9.5.9.5.9...", "....9.......9...", "7...7...7...7.5."), 0), p.comp([(0, .9, .85), (1.5, .45, .7), (2.5, .45, .75), (3.5, .4, .6)], "clean", -1, .5, (1, 6), amp_=1.1, wet=.5, easy=.45)],
    lambda p: [*(lambda a, b: [p.part(a, "clean", 1, -.12, .5, "guitar", amp_=1.25, eq=((3000, -6, .8), (420, 4, .8))), p.part(b, "tenor", 0, .2, .35, "horn", eq=((2600, -3, 1),))])(*p.trade("A", up=-12)),
               *(lambda a, b: [p.part(a, "tenor", 1, .1, .4, "horn", eq=((2600, -4, 1), (350, 2, 1))), p.part(b, "clean", 1, -.15, .6, "guitar", amp_=.8, eq=((3000, -7, .8), (420, 4, .8)))])(*p.trade("B", up=-12, back=-12)), p.part(p.below(p.lead("B", up=-12)), "horns", -6, .3, .5, "horn", far=True), p.part(p.lead("C"), "tenor", 0, .1, .4, "horn"), p.part(p.lead("C", up=-12), "clean", 0, -.2, .4, "guitar", amp_=1.3)],
    lambda p: [p.stabs([(.5, .3, .8), (1.5, .3, .8), (2.5, .3, .8), (3.5, .3, .8)], "rock", 0, -.5, (64, 67, 71), letters="B"), p.stabs([(0, .25, .9), (1.5, .25, .8), (3, .4, .9)], "trombone", 1, .4, (55, 59, 64), letters="AC"), p.perc("..h.l.h...h.l.hh", {"h": "bongoh", "l": "bongol"}, -4, -.45), p.reply([(2, "8", .4), (2.5, "5", .4), (3, "1", .8)], "tuba", 2, .1)],
    lambda p: p.menace(("trombone", "horns"), hero="tenor") + [p.growl("clean", 2, pan=-.1, style="guitar", amp_=2.2, eq=((3000, -4, .8),)), p.growl("bari", 1, pan=.15), p.roll((0, 0, 1, 0, 2, 0, 1, 0), "muted", 1, .3, (52, 59, 64), amp_=1.2, let=.05, easy=.3)] + [p.part([dict(b=4 * b + q, n=DRUM["cow"], len=.5, v=v) for b in range(3, 48, 4) for q, v in ((2, .7), (2.5, .9), (3, 1))], KIT, -6, .4, .3)]))

BAND["battle_b_own"] = (song("battle_b_own", "A A B C A B", ("g em c d g em am d7", "c c g g am am d7 d7", "g g g g c c d7 d7"),
    "d5! . d5 b4 . d5 e5 - | d5 . b4 . g4 - . . | e5! . e5 c5 . e5 g5 - | f#5 . d5 . a4 - . . | b4! . d5 g5 . b5 a5 - | g5 . e5 . b4 - . . | c5 - e5 - a5 - g5 - | f#5 - e5 - d5 - . .",
    "c5 - e5 - a5 - b5 - | a5 - f#5 - d5! d5 . .",
    "g5~ - - - - e5 c5 - | e5 - g5 - c6 - g5 - | b5~ - - - - g5 d5 - | g5 - d5 - b4 - . . | c5~ - - - - e5 a5 - | g5 - e5 - c5 - a4 - | d5 . d5 . f#5 . f#5 . | a5 . a5 . c6! - - -",
    "g4! b4 d5 . g5! . . . | . . . . . . . . | g4! b4 d5 . b5! . . . | . . . . . . . . | c5 e5 g5 . e5 g5 c6 . | g5 e5 c5 . e5 c5 g4 . | a4 d5 f#5 . d5 f#5 a5 . | c6 - a5 - f#5 - d5 -"), (
    lambda p: [p.low([(0, "1", .9), (1, "3", .9), (2, "5", .9), (3, "6", .9)], "bass", 2, turn=[(0, "8", .5), (.5, "6", .4), (1, "5", .9), (2, "3", .9), (3, "a", .9)], soft=[(0, "1", .5), (1, "3", .5), (2, "5", .5), (3, "6", .5)]), p.comp([(.5, .2, .7), (1.5, .2, .8), (2.5, .2, .7), (3.5, .2, .8)], "clean", -2, .4, (2, 6)),
               p.drums(p.beat("9.......8.......", "....r.......r...", "7...5...7...5...", ghost=False, crash=False, ride_in="", fills=False) + [dict(b=4 * b + q, on=w, v=v) for b in range(48) if p.hold(p.form[b // 8], b % 8) for q, w, v in ((0, "kick", .6), (1, "rim", .5), (2, "kick", .6), (3, "rim", .5))], -3), p.part(p.say(["g4 . d4 . b3,d4 g4 . .", "b4,a4 g4 . d4 g4! - . ."]), "bari", 1, -.2, .25, "horn")],
    lambda p: [p.drums(p.beat("9..5..9.9..5....", "....9.......9...", "7...7...7...7.o."), 0), p.stabs([(0, .4, .8), (1.5, .4, .8), (3, .4, .8)], "organ", -1, -.4, (62, 67, 71)), p.perc("....8.......8...", "clap", -6, .3, .5, only="B", always=True)],
    lambda p: [*(lambda a, b: [p.part(a, "tenor", 1, -.12, .3, "horn", eq=((2600, -3, 1),)), p.part(b, "clean", 1, .25, .5, "guitar", amp_=1.25, eq=((3000, -5, .8), (420, 4, .8)))])(*p.trade("A", back=-12, every=1)), p.part(p.lead("C"), "tenor", 0, -.1, .3, "horn"),
               p.part(p.lead("B", up=-12), "bari", 1, -.1, .35, "horn"), p.part(p.lead("B", up=-12), "trombone", 0, .2, .35, "horn"), p.part(p.below(p.lead("B")), "ooh", -3, .1, .5)],
    lambda p: [p.stabs([(0, .25, .9), (1.5, .25, .8), (3.5, .4, .9)], "brass", 0, -.45, (62, 67, 71, 74)), p.roll((0, 2, 1, 2, 3, None, None, None), "piano", -1, .5, (67, 71, 74, 79), .5, d=.3), p.perc("h..Lh..Lh..Lh.LL", {"h": "congal", "l": "congah"}, -5, .6)],
    lambda p: p.menace(("bari", "trombone"), ((0, 0, .4), (.5, 0, .4), (1.5, 0, .4), (2, 1, 1.7)), hero="bari")))

# ---------------------------------------------------------------- Redwater: E with an F above it, which sounds like dust and noon
BAND["redwater_own"] = (song("redwater_own", "A A B C A B", ("em em f em am g f em", "am am em em f g em em", "e5 e5 e5 e5 am g f e5"),
    "b4! - - e5 - - f5 e5 | b4~ - - - - - . . | a4! - - c5 - - f5 - | e5~ - - - - - . . | c5! - - e5 - - a5 g5 | g5 - - d5 - - b4 - | a4 - c5 - f5 - a5 - | g5 f5 e5~ - - - . .",
    "c5 - f5 - a5 - c6 - | b5! - - - e5 - . .",
    "e5~ - - - a5 - - - | c6~ - - - b5 - a5 - | g5~ - - - b5 - - - | e5~ - - - - - - - | f5~ - - - a5 - - - | g5~ - - - b5 - - - | e5~ - - - g5 - f5 - | e5~ - - - - - b4 -",
    "e4! . e4,e4 e4 . f4 e4! . | . . . . . . . . | e4! . e4,e4 e4 . g4 b4! . | . . . . . . . . | a4 - e5 - c5 - e5 - | g4 - d5 - b4 - d5 - | f4 - c5 - a4 - c5 - | b4 - e5 - f5 - e5 -", scale=SCALE_F, launch=True), (
    lambda p: [p.low([(0, "1", .5), (.5, "1", .25), (.75, "1", .25), (1, "5", .5), (2, "1", .5), (2.5, "1", .25), (2.75, "1", .25), (3, "5", .5)], "pick", 2), p.perc("9.679.679.679.67", "blockl", -7, .4), p.comp([(0, .9, .7), (1, .2, .5), (1.5, .2, .5), (2, .9, .7), (3, .2, .5), (3.5, .2, .5)], "nylon", -1, -.35, (1, 6)),
               p.drums(p.beat("9.......8.......", "r.......r.....r.", "................", ghost=False, crash=False, ride_in="", fills=False), -3), p.part(p.say(["e5 - b5 - a5 b5 - -", "b5 - e5 - f5 e5 - -"]), "whistle", -3, .2, .9, "wind", far=True)],
    lambda p: [p.drums(p.beat("9...9...9...9...", "..5.9.55..5.9.55", "7.......7.......", on="ride"), 1), p.comp([(0, .9, .85), (1, .4, .6), (1.5, .4, .7), (2, .9, .85), (3, .4, .6), (3.5, .4, .7)], "twelve", -3, .5, (1, 6)), p.perc("....9.......9...", "tamb", -7, -.5), p.comp([(0, 3.8, .8)], "clean", -6, -.5, (0, 4), amp_=1.6, wet=.8, let=.5)],
    lambda p: [*soli(p, p.lead("A", "C"), "trumpet", 1, -.12, "horn", 1, far=True, wet=.3, eq=((2800, -4, 1),)), p.part(p.lead("B"), "whistle", -1, .15, .6, "voice", far=True), p.part(p.lead("B", up=-12), "choir", -1, -.1, .5, far=True), p.part(p.lead("A", up=-12), "clean", -5, .3, .6, "guitar", amp_=1.7)],
    lambda p: [p.roll((0, 1, 2, 3, 2, 1, 2, 1), "nylon", 0, .45, (64, 67, 71, 76)), p.drone("strings", -1, (59, 64, 67, 71)), p.perc("9.66966696669669", "cast", -6, -.6), p.stabs([(0, .25, .9), (1.5, .25, .8), (3, .5, .9)], "brass", -2, -.4, (59, 64, 67))],
    lambda p: p.menace(("trombone", "horns"), ((0, 0, .9), (1, 0, .4), (1.5, 0, .4), (2, 1, 1.7)), hero="trumpet") + [p.growl("clean", 0, pan=.1, style="guitar", amp_=2.0, eq=((3000, -5, .8),)), p.roll((0, 0, 1, 0, 0, 0, 2, 0), "nylon", -1, -.35, (52, 57, 64), let=.06, easy=.3)]))

BAND["redwater_b_own"] = (song("redwater_b_own", "A A B C A B", ("em f em f am em f em", "c g f em c g f em", "em em f f am am f em"),
    "e5! . . b4 . . e5 - | f5 - e5 - c5 - a4 - | b4! . . g4 . . b4 - | c5 - a4 - f4 - . . | a4! . . c5 . . e5 - | g5 - e5 - b4 - g4 - | a4 c5 f5 a5 - f5 c5 a4 | b4 - - - e5! - . .",
    "c6 - a5 - f5 - c5 - | e5 - b4 - e4! - . .",
    "e5~ - - - - - g5 - | d5~ - - - - - b4 - | c5~ - - - - - f5 - | e5~ - - - - - - - | g5~ - - - - - e5 - | b5~ - - - - - g5 - | a5~ - - - f5 - c5 - | b4 - e5 - g5 - b5 -",
    "b4! b4 . e5 . b4 e5! . | . . . . . . . . | c5! c5 . f5 . c5 f5! . | . . . . . . . . | a4 c5 e5 a5 - e5 c5 - | c5 e5 a5 c6 - a5 e5 - | f5 a5 c6 - a5 - f5 - | e5! - - - . . . .", scale=SCALE_F, launch=True), (
    lambda p: [p.low([(0, "1", 1.4), (1.5, "1", .4), (2, "5", .9), (3, "1", .4), (3.5, "a", .4)], "upright", 3, turn=[(0, "8", .9), (1, "5", .4), (1.5, "3", .4), (2, "1", .9), (3.5, "a", .4)]), p.roll((0, None, 2, 1, None, 2, 1, None), "marimba", -2, -.35, (55, 59, 64), .5), p.perc("9..6..9.9..6..9.", "blockh", -9, .4),
               p.drums(p.beat("9.....7.........", "............r...", "................", ghost=False, crash=False, ride_in="", fills=False), -3), p.part(p.say(["e4/ - . b3 e4 f4,e4 - .", "a3/ - c4 . f4,e4 c4 b3 -"]), "bassoon", 1, .1, .5, "horn")],
    lambda p: [p.drums(p.beat("9.....7.9.....5.", "............9...", "7...5...7...5..."), -1), p.comp([(0, 1.4, .85), (1.5, .4, .7), (2, 1.4, .8), (3.5, .4, .6)], "nylon", 1, .5, (1, 6), wet=.5), p.perc("h.hLh.h.h.hLhL..", {"h": "congal", "l": "congah"}, -3, -.45)],
    lambda p: [*(lambda a, b: [p.part(a, "trumpet", 1, -.12, .35, "horn", eq=((2800, -4, 1), (500, 3, 1))), p.part(b, "clean", 2, .2, .6, "guitar", amp_=1.3, eq=((3000, -5, .8), (300, 4, .8)))])(*p.trade("A", "C", up=-12, back=-12)),
               p.part(p.lead("B"), "whistle", -1, .15, .6, "voice", far=True), p.part(p.lead("B", up=-12), "horns", 1, -.1, .5, "horn", far=True), p.part(p.below(p.lead("B", up=-12)), "slow", -4, .2, .5)],
    lambda p: [p.comp([(0, .2, .9), (.75, .2, .7), (1.5, .2, .9), (3, .2, .9)], "nylon", 1, -.3, (2, 6)), p.reply([(1.5, "8", .4), (2, "u", .4), (2.5, "5", .4), (3, "1", .9)], "bari", 3, .2, style="horn"), p.drone("strings", -3, (52, 59, 64), letters="B"), p.perc("9.66..9.9.66....", "cast", -6, .6)],
    lambda p: p.menace(("trombone", "horns"), ((0, 0, 1.3), (1.5, 0, .4), (2, 1, 1.8)), thump=((0, 1), (1.5, .7), (2, .9), (3.5, .6)), hero="trumpet") + [p.growl("clean", 3, every=2, pan=-.15, style="guitar", amp_=2.0, eq=((3000, -5, .8),)), p.growl("tuba", 2, every=2), p.roll((0, None, 0, 1, None, 0, 2, 1), "marimba", 0, .35, (52, 57, 64), easy=.3)]))

# ---------------------------------------------------------------- the dam: a spy in a tuxedo, and then a court orchestra that owns a drum kit
BAND["dam_own"] = (song("dam_own", "A A B C A B", ("em em am b7 em em am b7", "c d g em am am b7 b7", "em em em em c c b7 b7"),
    "e4! - g4 - b4 - d#5 - | e5 - - b4 - - . . | a4! - c5 - e5 - g5 - | f#5 - - d#5 - - . . | e5! - d#5 - e5 - g5 - | b5 - - g5 - - e5 - | c5 - a5 - g5 - e5 - | d#5 - f#5 - b4 - . .",
    "c6 - a5 - e5 - c5 - | b4! - . b4 b4! - . .",
    "g5~ - - - e5 - c5 - | a5~ - - - f#5 - d5 - | b5~ - - - - - d5 - | g5~ - - - - - - - | e5 - - c5 - - a4 - | c5 - - e5 - - a5 - | f#5~ - - - d#5 - - - | b5 - a5 - f#5 - d#5 -",
    "e5! . . e5 . . e5! . | . . . . . . . . | g5! . . g5 . . g5! . | . . . . . . . . | e5 g5 c5 e5 g4 c5 e4 g4 | c5 e5 g5 c6 - g5 e5 - | d#5 f#5 b4 d#5 f#4 b4 d#4 f#4 | b4 d#5 f#5 a5 b5! - . .", kit=JAZZ, swing=.15, launch=True), (
    lambda p: [p.low([(0, "1", .9), (1, "3", .9), (2, "5", .9), (3, "a", .9)], "upright", 3, turn=[(0, "8", .6), (1, "x", .1), (1.5, "6", .4), (2, "5", .6), (3, "3", .4), (3.5, "a", .4)]), p.comp([(1, .3, .7), (2.5, .15, .45), (3, .15, .7)], "jazz", -4, .35, (2, 6), easy=.55), p.drums(p.beat("7...............", "................", "7...7..57...7..5", on="ride", ghost=False, crash=False, ride_in="", fills=False), -5),
               p.part(p.say(["b5 - g5 - e5 - d#5 -", "e5 - g5 - b5 - d6 -"]), "vibes", -1, -.3, .7, far=True), p.drums([dict(b=4 * b + q, on=w, v=v) for b in range(48) if p.hold(p.form[b // 8], b % 8) for q, w, v in (((3, "tom", .6), (3.33, "floor", .7), (3.66, "low", .9)) if b % 4 == 1 else ((2.5, "snare", .5), (3, "floor", .9)))], -2)],
    lambda p: [p.drums(p.beat("9.....6.9.......", "....8.......8...", "7...7..57...7..5", on="ride"), 0), p.stabs([[(3.5, .4, .8)], [(1.5, .25, .7)], [], [(0, .25, .8), (.5, .2, .55), (2.5, .5, .9)]], "brass", 0, -.45, (59, 64, 67, 71), letters="AC"), p.stabs([[(0, .9, .7)], [(2.5, .3, .8), (3.5, .4, .6)]], "trombone", -1, -.45, (55, 59, 64), letters="B"), p.drums([dict(b=4 * b + q, on="snare", v=v) for b in range(48) if b % 4 in (1, 3) and not p.hold(p.form[b // 8], b % 8) and b % 8 != 7 for q, v in (((1.5, .25), (1.75, .35), (2.5, .5), (2.75, .3)) if b % 4 == 1 else ((.75, .3), (2.25, .3), (2.5, .4), (3.5, .6)))], -6)],
    lambda p: [*(lambda a, b: [p.part(a, "flute", 1, -.15, .35, "wind"), p.part([{**e, "n": e["n"] + 12} for e in a], "piccolo", -6, -.1, .4, "wind"), p.part(b, "trombone", 2, .2, .25, "horn"), p.part(b, "upright", -1, .1, .1)])(*p.trade("A", back=-12)),
               p.part(p.lead("C"), "trumpet", 0, -.1, .35, "horn"), p.part(p.lead("C", up=-12), "trombone", 0, .2, .3, "horn"), *soli(p, p.lead("B", up=-12), "clarinet", 1, 0, "wind", 1), p.part(p.lead("B", up=-12), "vibes", -3, .25, .5)],
    lambda p: [p.stabs([(0, .2, 1), (1.5, .3, .9), (3, .5, 1)], "trumpet", 0, .4, (67, 71, 76)), p.reply([(1, "8", .3), (1.5, "u", .3), (2, "5", .3), (2.5, "8", .3), (3, "1", .8)], "bari", 3, -.3, style="horn"), p.perc("h.LLh...h.LLh.LL", {"h": "bongoh", "l": "bongol"}, -3, -.6)],
    lambda p: p.menace(("trombone", "horns"), ((0, 0, .4), (1, 0, .4), (1.5, 0, .4), (2, 1, 1.8)), thump=((0, 1), (.5, .5), (2, .95), (3, .7)), hero="bari") + [p.roll((0, 1, 2, 3, 2, 1, 3, 1, 2, 0, 1, 2, 3, 2, 1, 0), "piano", 4, .25, (59, 64, 67, 71), easy=.3), p.growl("bari", 1, every=2, pan=-.1)]))

BAND["dam_b_own"] = (song("dam_b_own", "A A B C A B", ("em b7 em am d g c b7", "g d em bm7 c g am b7", "em em b7 b7 am am b7 b7"),
    "e5! f#5 g5 e5 b5 - g5 - | f#5 g5 a5 f#5 b4 - d#5 - | e5! f#5 g5 a5 b5 - e5 - | c6 b5 a5 g5 a5 - e5 - | f#5! g5 a5 f#5 d5 - f#5 - | g5 a5 b5 g5 d5 - b4 - | c5 d5 e5 c5 g5 - e5 - | f#5 e5 d#5 f#5 b4 - . .",
    "c5 e5 g5 c6 - g5 e5 - | f#5 - a5 - b5! - . .",
    "b5~ - - - a5 g5 - - | a5~ - - - f#5 d5 - - | g5~ - - - f#5 e5 - - | f#5~ - - - d5 b4 - - | e5 - g5 - c6 - b5 - | d5 - g5 - b5 - g5 - | c5 - e5 - a5 - g5 - | f#5~ - - - d#5 - - -",
    "e5! b4 e5 g5 b5! . . . | . . . . . . . . | d#5! b4 d#5 f#5 a5! . . . | . . . . . . . . | c6 - a5 - e5 - c5 - | a4 - c5 - e5 - a5 - | f#5 - d#5 - b4 - d#5 - | f#5 g5 a5 b5 c6 - b5 -", launch=True), (
    lambda p: [p.low([(0, "1", .5), (1, "5", .5), (2, "1", .5), (3, "5", .5)], "tuba", 3, turn=[(0, "1", .4), (.5, "3", .4), (1, "5", .4), (1.5, "6", .4), (2, "8", .8), (3, "a", .4)], eq=((90, 3, .8),)), p.roll((0, None, 2, 1, 3, None, 2, 1), "pizz", -3, .35, (59, 64, 67, 71), .5, easy=.5),
               p.drums(p.beat("9.......8.......", "....r.......r...", "................", ghost=False, crash=False, ride_in="", fills=False), -4), p.part(p.say(["b5,a5 g5,f#5 e5 . b4 - . .", "a5,b5 c6,b5 a5 . f#5 - . ."]), "harpsi", 0, -.2)],
    lambda p: [p.drums(p.beat("9.....5.9.......", "....8.......8...", "7...5...7...5..."), -1), p.stabs([[(1, .3, .7), (3, .4, .8)], [(1, .3, .6), (1.5, .3, .8)]], "pizz", 0, -.4, (59, 64, 67, 71), easy=.4), p.stabs([(0, .4, .85), (2.5, .3, .6)], "strings", -2, .4, (55, 59, 64))],
    lambda p: [*(lambda a, b: [p.part(a, "harpsi", 0, -.2, .3, eq=((3800, -5, .7),)), p.part([{**e, "n": e["n"] - 12} for e in a], "pizz", -1, -.1, .3), p.part(b, "bassoon", 2, .2, .3, "horn"), p.part(b, "clarinet", -2, .1, .3, "wind")])(*p.trade("A", back=-12)),
               p.part(p.lead("C"), "trumpet", 0, 0, .35, "horn"), p.part(p.lead("C", up=-12), "bassoon", 0, .2, .3, "horn"), p.part(p.lead("B", up=-12), "horns", 2, -.1, .45, "horn"), p.part(p.lead("B"), "oboe", -3, .2, .4, "wind"), p.part(p.lead("B", up=-12), "cello", -1, .3, .4, "fiddle")],
    lambda p: [p.part(p.below(p.lead("A"), 2), "recorder", -4, -.5, .4, "wind"), p.roll((0, 1, 2, 3, 2, 3, 1, 2), "harpsi", 0, -.3, (64, 67, 71, 76), eq=((3800, -5, .7),), easy=.3), p.stabs([(0, .4, .9), (1.5, .4, .8), (2, .7, .9)], "trumpet", -1, .4, (67, 71, 76), letters="BC"), p.reply([(2, "8", .3), (2.5, "5", .3), (3, "1", .8)], "trombone", 2, .1, style="horn"), p.part([dict(b=4 * b + q, n=47, len=1, v=v) for b in range(7, 48, 8) for q, v in ((2, .6), (2.5, .7), (3, .8), (3.5, .9))], "timpani", -3, 0, .3)],
    lambda p: p.menace(("trombone", "horns"), ((0, 0, 1.3), (1.5, 0, .4), (2, 1, 1.7)), hero="trombone") + [p.roll((0, 1, 2, 1, 3, 2, 1, 2), "harpsi", 2, .3, (52, 59, 64, 67), eq=((3800, -4, .7),), easy=.3), p.roll((0, 0, 1, 1, 2, 2, 1, 1), "cello", 1, -.3, (47, 52, 59), d=.22, easy=.3), p.growl("trombone", 1, every=2)]))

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
    "g4! . b4 . d5 . g5! . | . . . . . . . . | f#4! . a4 . c5 . f#5! . | . . . . . . . . | e5,g5 c6 g5 e5 e5,g5 c6 g5 e5 | c5,e5 g5 e5 c5 c5,e5 g5 e5 c5 | d5,f#5 a5 f#5 d5 d5,f#5 a5 f#5 d5 | c6 a5 f#5 d5 c5 a4 f#4 d4", launch=True), (
    lambda p: [p.low([(0, "1", .5), (2, "5", .5), (3.5, "a", .4)], "tuba", 2, turn=[(0, "1", .4), (1, "3", .4), (1.5, "5", .3), (2, "6", .4), (2.5, "5", .3), (3, "3", .4), (3.5, "a", .4)], eq=((90, 3, .8),)), p.part([dict(b=e["b"] + 1, n=e["n"], len=.3, v=.8) for e in [dict(b=2 * k, n=root(p.chord(2 * k)) + 12) for k in range(96)] if not p.hold(p.form[int(e["b"] // 32)], int(e["b"] % 32 // 4))], "bottle", -2, -.3, .2),
               p.roll((0, 2, 3, 1, 2, 3, None, 3), "banjo", -2, .35, (62, 67, 71, 74), .5, let=.25), p.comp([(1, .12, .8), (3, .12, .8)], "mandolin", -8, -.4, (2, 6), up=12, easy=.5, eq=((3500, -5, .7),)), p.part(p.say(["d5,e5 g5 b5 . g5,e5 d5 . .", "c5,d5 f#5 a5 . f#5,d5 c5 . ."]), "banjo", 2, 0, .25), p.props([(3, cluck(0)), (3.33, cluck(1)), (3.66, cluck(2, 1.0, True))], [(2.6, moo(1))], level=-3, pan=.25)],
    lambda p: [p.drums(p.beat("9.......9.......", "5...7...5...7.5.", "................", ride_in="", ghost=False, fills=False), -2, kit=BRUSH), p.comp([(1, .15, .6), (1.5, .12, .35), (3, .15, .6)], "nylon", -5, .15, (2, 6), easy=.6), p.stabs([[(1, .2, .7), (3, .2, .8)], [(1, .2, .7), (2.5, .2, .5), (3, .2, .8)]], "pizz", -4, -.3, (55, 59, 62), easy=.4), p.perc("....8.......8...", "clap", -8, -.3, .5, only="B", always=True)],
    lambda p: [*(lambda a, b: [p.part(a, "fiddle", 1, .05, .35, "fiddle", eq=((2800, -4, 1), (420, 3, 1))), p.part(b, "banjo", 1, -.2, .25, let=.3), p.part(b, "mandolin", -3, .2, .25, let=.3)])(*p.trade("A", up=-12, back=-12)), p.part(p.lead("C"), "banjo", 1, .1, .25, let=.3), p.part(p.lead("C", up=-12), "mandolin", 1, -.25, .25, let=.3), p.part(p.lead("B", up=-12), "fiddle", 1, .15, .35, "fiddle", eq=((2800, -4, 1), (420, 3, 1))), p.part(p.lead("B"), "whistle", -3, -.15, .5, "voice"), p.part(p.below(p.lead("B", up=-12)), "harmonica", -5, .35, .3, "harp")],
    lambda p: [p.stabs([(.5, .25, .8), (1.5, .25, .8), (2.5, .25, .8), (3.5, .25, .8)], "honky", 0, -.35, (62, 67, 71)), p.reply([(1, "1", .3), (1.5, "5", .3), (2, "8", .3), (2.5, "5", .3), (3, "1", .8)], "tuba", 3, 0), p.part(p.below(p.lead("B", up=-12), 1), "fiddle", 0, .5, .35, "fiddle", eq=((2800, -4, 1),))],
    lambda p: p.menace(("trombone", "horns"), ((0, 0, .8), (1, 0, .4), (2, 1, 1.8)), thump=((0, 1), (1, .5), (2, .9), (3, .6)), hero="trombone") + [p.roll((0, 2, 3, 1, 2, 3, 0, 3), "banjo", 1, .3, (50, 55, 59, 62), let=.15, easy=.35), p.roll((0, 0, 1, 1, 2, 2, 1, 0), "cello", 1, -.3, (43, 50, 55), d=.22, easy=.3), p.growl("tuba", 2)]))

BAND["corn_b_own"] = (song("corn_b_own", "A A B C A B", ("em em em em am am em b7", "c c g g am am b7 b7", "em em em em am am b7 b7"),
    "e5! - . g5/ . e5 d5 - | b4 - - . . . b4 d5 | e5! - . g5/ . e5 d5 - | b4 - - . . . g4 b4 | c5! - . e5 . c5 a4 - | g5/ - e5 - c5 - a4 - | b4 - . e5 . d5 b4 - | f#4 - a4 - b4! - . .",
    "g5/ - . e5 . d5 b4 - | d#5 - f#5 - b4! - . .",
    "g5/~ - - - - - e5 - | c5 - e5 - g5 - - - | d5/~ - - - - - b4 - | g4 - b4 - d5 - - - | e5/~ - - - - - c5 - | a4 - c5 - e5 - a5 - | f#5~ - - - - - d#5 - | b4 - d#5 - f#5 - a5 -",
    "e4! . . e4 g4 . e4! . | . . . . . . . . | e4! . . e4 b4 . g4! . | . . . . . . . . | a4 - c5 - e5 - c5 - | a5 - g5 - e5 - c5 - | b4 - d#5 - f#5 - d#5 - | a5 - f#5 - d#5 - b4 -", swing=.14), (
    lambda p: [p.low([(0, "1", .9), (2, "5", .9), (3.5, "a", .4)], "upright", 3, turn=[(0, "1", .9), (1, "3", .4), (1.5, "5", .4), (2, "6", .4), (2.5, "5", .4), (3, "3", .4), (3.5, "a", .4)], soft=[(0, "1", .8), (2, "1", .6)]), p.part([dict(b=4 * b + q, n=41, len=1, v=v) for b in range(48) for q, v in ((0, .9), (2, .6))], "taiko", -5, 0, .15), p.comp([(1.5, .3, .8), (3, .3, .6)], "steel", -2, .35, (0, 4)),
               p.drums(p.beat("9...............", "............r...", "................", ghost=False, crash=False, ride_in="", fills=False), -4), p.part(p.say(["b4,d5 e5 . d5 b4 g4 e4 .", "e5,g5 a5 . g5 e5 d5 b4 ."]), "banjo", 1, -.15, .3), p.props([(3.3, cluck(3))], [(3.3, cluck(0, 1.0, True))], level=-5, pan=.3)],
    lambda p: [p.drums(p.beat("9.....6.9.......", "....8.......8...", "7.......7......."), -1), p.comp([(0, .9, .9), (1.5, .4, .7), (2, .9, .8), (3.5, .4, .7)], "clean", 1, .5, (0, 4), amp_=1.2)],
    lambda p: [*(lambda a, b: [p.part(a, "harmonica", 1, -.12, .35, "harp", eq=((2600, -5, 1), (600, 3, 1))), p.part(b, "clean", 2, .2, .5, "guitar", amp_=1.35, eq=((3000, -5, .8), (350, 4, .8)))])(*p.trade("A", up=-12, back=-12)),
               p.part(p.lead("C", up=-12), "harmonica", 0, -.1, .3, "harp"), p.part(p.lead("C", up=-12), "clean", 1, .2, .4, "guitar", amp_=1.3), p.part(p.lead("B", up=-12), "trombone", 1, .1, .35, "horn"), p.part([{**e, "mark": "/~"} for e in p.lead("B", up=-12)], "clean", 1, -.2, .5, "guitar", amp_=1.3, eq=((3000, -5, .8),))],
    lambda p: [p.stabs([(.5, .3, .8), (1.5, .3, .9), (2.5, .3, .8), (3.5, .3, .9)], "honky", 0, -.4, (59, 64, 67)), p.reply([(1.5, "1", .4), (2, "5", .4), (2.5, "u", .4), (3, "8", .8)], "bari", 2, .3, style="horn"), p.perc("..7...7...7...7.", "tamb", -10, -.6)],
    lambda p: p.menace(("tuba", "trombone"), ((0, 0, 1.3), (1.5, 0, .4), (2, 1, 1.8)), hero="trombone")))

# ---------------------------------------------------------------- the airport: the lounge, and then everybody's gate is the last one
BAND["airport_own"] = (song("airport_own", "A A B C A B", ("gmaj7 em7 am7 d7 gmaj7 em7 am7 d7", "cmaj7 d7 bm7 em7 cmaj7 d7 gmaj7 d7", "em7 em7 am7 am7 d7 d7 gmaj7 d7"),
    "f#5! - - d5 - - b4 - | d5 - - b4 - - g4 - | e5! - - c5 - - g4 - | c5~ - - - - - . . | b5! - - f#5 - - d5 - | g5 - - d5 - - b4 - | c5 - e5 - g5 - b5 - | a5~ - - f#5 - - . .",
    "e5 - g5 - c6 - b5 - | a5 - f#5 - d5 - . .",
    "e5~ - - - g5 - b5 - | a5~ - - - f#5 - c5 - | d5~ - - - f#5 - a5 - | g5~ - - - - - - - | b5 - g5 - e5 - g5 - | c6 - a5 - f#5 - a5 - | b5~ - - - - - f#5 - | a5~ - - - f#5 - - -",
    "g5! . e5 . d5 . b4! . | . . . . . . . . | g5! . e5 . c5 . a4! . | . . . . . . . . | f#5 - - a5 - - c6 - | a5 - - f#5 - - d5 - | b4 - d5 - f#5 - b5 - | a5 - f#5 - c5 - . .", kit=BRUSH), (
    lambda p: [p.low([(0, "1", 1.4), (1.5, "5", .4), (2, "5", 1.4), (3.5, "1", .4)], "upright", 2), p.comp([(0, .6, .7), (.75, .5, .55), (1.5, .8, .75), (2.5, .5, .6), (3.25, .6, .65)], "nylon", 0, .35, (2, 6), gap=.004), p.perc("6..6..6...6..6..", "rim", -12, -.3), p.perc("7353735373537353", "shaker", -10, .5),
               p.drums(p.beat("7.....5.7.....5.", "................", "................", ghost=False, crash=False, ride_in="", fills=False), -4), p.part(p.say(["g5 - b5 - d6 - . .", "c6 - a5 - e5 - . ."]), "vibes", -2, -.2, .7, far=True)],
    lambda p: [p.drums(p.beat("9.....6.9.....6.", "...5..7...5.7...", "8.5.8.5.8.5.8.5.", on="ride"), 0, kit=JAZZ), p.stabs([(0, 1.3, .7), (1.5, .9, .6), (3, .8, .7)], "ep", -2, -.4, (59, 62, 66, 69)), p.perc("h..Lh..Lh..Lh.LL", {"h": "congal", "l": "congah"}, -5, .45)],
    lambda p: [p.part(p.lead("A", "C"), "flute", 1, -.1, .5, "wind"), p.part(p.lead("A", "C", up=-12), "vibes", -2, .3, .5), p.part(p.lead("B"), "ooh", 1, .05, .5), p.part(p.lead("B"), "flute", -2, -.2, .5, "wind"), p.part(p.below(p.lead("B")), "ooh", -2, .3, .5)],
    lambda p: [p.drone("strings", 0, (62, 66, 71, 74)), p.roll((0, 1, 2, 3, 2, 3, 1, 2), "vibes", -2, .5, (71, 74, 78, 81), .25, d=.5), p.stabs([(.5, .25, .7), (1.5, .3, .8), (3, .3, .7)], "mute", -2, -.4, (67, 71, 74)), p.perc("..7...7...7...77", "tri", -12, .7)],
    lambda p: p.menace(("trombone", "horns"), ((0, 0, .5), (.75, 0, .4), (1.5, 1, .4), (2, 1, 1.7)), thump=((0, 1), (.75, .6), (2, .95), (3, .6)))))

BAND["airport_b_own"] = (song("airport_b_own", "A A B C A B", ("am7 d7 gmaj7 cmaj7 am7 b7 em7 em7", "cmaj7 bm7 am7 gmaj7 cmaj7 bm7 am7 d7", "em7 em7 am7 am7 b7 b7 em7 b7"),
    "e5! . c5 . e5 . g5 . | f#5 . d5 . a4 - . . | f#5! . d5 . f#5 . a5 . | g5 . e5 . b4 - . . | e5! . c5 . e5 . a5 . | b5 . a5 . f#5 . d#5 . | e5 - g5 - b5 - g5 - | e5! - - - . . . .",
    "g5 - b5 - d6 - b5 - | e5! e5 . e5 . e5! . .",
    "b5~ - - - g5 - e5 - | a5~ - - - f#5 - d5 - | g5~ - - - e5 - c5 - | f#5~ - - - d5 - b4 - | e5 - g5 - b5 - g5 - | d5 - f#5 - a5 - f#5 - | c5 - e5 - g5 - e5 - | f#5 - a5 - c6 - a5 -",
    "b4! e5 . g5 . b5! . . | . . . . . . . . | c5! e5 . a5 . c6! . . | . . . . . . . . | a5 . f#5 . d#5 . f#5 . | b5 . a5 . f#5 . a5 . | g5 . e5 . b4 . e5 . | d#5 - f#5 - b4 - . .", launch=True), (
    lambda p: [p.low([(0, "1", .7), (.75, "1", .25), (1, "5", .9), (2, "5", .7), (2.75, "5", .25), (3, "1", .9)], "bass", 3, turn=[(0, "8", .7), (1, "6", .4), (1.5, "5", .4), (2, "3", .7), (3, "1", .4), (3.5, "a", .4)]), p.comp([(0, .2, .8), (.5, .2, .6), (1.25, .2, .8), (2.25, .2, .8), (3, .2, .7)], "nylon", 0, .35, (2, 6), gap=.006, easy=.5, eq=((3500, 4, .7),)), p.perc("7...5...7...5...", "shaker", -10, .6),
               p.drums(p.beat("7..57...7..57...", "................", "................", ghost=False, crash=False, ride_in="", fills=False), -4), p.part(p.say(["e5 g5 b5 . g5 b5 . .", "c6 a5 e5 . a5 c6 . ."]), "flute", 1, -.2, .4, "wind")],
    lambda p: [p.drums(p.beat("9..59...9..59...", "......8.......8.", "7...5...7...5..."), -2), p.stabs([(0, .25, .8), (1.5, .4, .85), (3.25, .25, .8)], "ep", 1, -.4, (59, 62, 66, 69)), p.perc("..L.....L...L.hh", {"h": "floor", "l": "low"}, -5, 0)],
    lambda p: [*(lambda a, b: [p.part(a, "flute", 1, -.15, .35, "wind"), p.part(a, "ooh", -3, -.1, .4), p.part(b, "nylon", 2, .25, .35, "guitar", eq=((3400, 5, .6),)), p.part(b, "trombone", -2, .15, .3, "horn")])(*p.trade("A", back=-12)),
               p.part(p.lead("C"), "flute", 1, -.1, .4, "wind"), p.part(p.lead("C", up=-12), "nylon", 0, .2, .3, "guitar"), *soli(p, p.lead("B", up=-12), "trombone", 1, 0, "horn", 1), p.part(p.lead("B"), "whistle", -1, .15, .5, "voice")],
    lambda p: [p.stabs([(0, .25, .9), (1.25, .25, .8), (3.5, .3, .9)], "trumpet", 0, -.45, (67, 71, 74, 78), letters="BC"), p.roll((0, 2, 1, 3, None, None, None, None), "piano", 0, .5, (71, 74, 79, 83), .25), p.perc("h...L.h...h.L.LL", {"h": "timbl", "l": "timbh"}, -6, .3), p.reply([(2, "8", .3), (2.75, "5", .3), (3.25, "1", .6)], "bari", 1, .2, style="horn")],
    lambda p: p.menace(("bari", "trombone"), ((0, 0, .4), (.75, 0, .4), (1.5, 0, .4), (2, 1, 1.8)), thump=((0, .7), (1, 1), (2, .7), (3, 1)), hero="trombone") + [p.roll((0, 2, 1, 3, 2, 1, 3, 2), "nylon", 2, .3, (52, 57, 62, 66), let=.1, easy=.35, eq=((3600, 7, .6),)), p.drone(("trombone"), 1, (43, 50, 55), pan=-.2, style="horn"), p.growl("bari", 1)]))

# ---------------------------------------------------------------- the ski valley: the hut at lunch, and the way down
BAND["ski_own"] = (song("ski_own", "A A B C A B", ("g g d7 d7 d7 d7 g g", "c c g g am d7 g d7", "g g g g c g d7 d7"),
    "d5! . g5 . b5 a5 g5 . | d5 . b4 . d5 - . . | c5! . f#5 . a5 g5 f#5 . | d5 . c5 . a4 - . . | f#5! . a5 . c6 b5 a5 . | f#5 . d5 . f#5 - . . | g5 a5 b5 . a5 g5 d5 . | b4 . d5 . g5! - . .",
    "b5 . g5 . d5 b4 d5 . | g5! . d5 . g4! - . .",
    "e5 - g5 - c6~ - - - | g5 - e5 - g5~ - - - | d5 - g5 - b5~ - - - | g5 - d5 - b4~ - - - | c5 - e5 - a5 - g5 - | f#5 - a5 - c6 - a5 - | b5~ - - - g5 - - - | a5 - f#5 - d5 - c5 -",
    "b5! d5 b5 d5 b5! . . . | . . . . . . . . | b5! g5 b5 g5 b5! . . . | . . . . . . . . | c6 . g5 . e5 . g5 . | b5 . g5 . d5 . g5 . | a5 f#5 d5 f#5 a5 f#5 d5 f#5 | c6 - a5 - f#5 - d5 -", launch=True), (
    lambda p: [p.low([(0, "1", .4), (1, "5", .4), (2, "1", .4), (3, "5", .4)], "tuba", 3, turn=[(0, "1", .3), (.5, "1", .2), (1, "3", .4), (1.5, "5", .3), (2.5, "8", .3), (3, "5", .3), (3.5, "a", .5)], eq=((90, 3, .8),)), p.stabs([(.5, .2, .6), (1.5, .2, .9), (2.5, .2, .6), (3.5, .2, .9)], "accordion", -3, .35, (59, 62, 67), easy=.5),
               p.drums(p.beat("9.......9.......", "............r...", "................", ghost=False, crash=False, ride_in="", fills=False), -5), p.part(p.say(["g4 - b4 - d5 - g5 -", "g5 - d5 - b4 - g4 -"]), "horns", 1, 0, .7, "horn", far=True), p.props([(3.2, cuckoo(0))], [(2.5, yodel(67, .25)), (3, yodel(76, .5))], level=-6, pan=.3)],
    lambda p: [p.drums(p.beat("9.......9.......", "..6...7...6...7.", "................", ride_in="", ghost=False), -2, kit=BRUSH), p.comp([(1.5, .15, .5), (3.5, .15, .6)], "nylon", -6, .15, (2, 6), easy=.5), p.stabs([[(1, .2, .6), (3, .2, .7)], [(1, .2, .6), (2.5, .2, .5), (3.5, .2, .7)]], "pizz", -3, -.3, (55, 59, 62), easy=.4), p.perc("7...............", "sleigh", -12, .45), p.perc("............8...", "clap", -9, -.4, .4)],
    lambda p: [*(lambda a, b: [p.part(a, "accordion", 1, -.1, .3, "flat", eq=((2800, -5, 1),)), p.part(a, "clarinet", 0, -.2, .3, "wind"), p.part(b, "trombone", 1, .2, .3, "horn"), p.part(b, "accordion", -2, .1, .3)])(*p.trade("A", up=-12, back=-12)),
               p.part(p.lead("C"), "clarinet", 1, -.1, .35, "wind"), p.part(p.lead("C", up=-12), "accordion", 0, .15, .3), *soli(p, p.lead("B", up=-12), "trumpet", 1, -.1, "horn", 1, eq=((2800, -3, 1),)), p.part(p.lead("B", up=-12), "clarinet", -4, .25, .4, "wind")],
    lambda p: [p.reply([(0, "1", .2), (.5, "5", .2), (1, "8", .3), (1.5, "5", .2), (2, "5", .2), (2.5, "8", .3), (3, "1", .8)], "tuba", 3, 0), p.part(p.below(p.lead("A"), 1), "ocarina", -5, -.45, .4, "wind"), p.roll((0, 1, 2, 3, 2, 1, 2, 1), "violin", -3, .5, (59, 62, 67, 71), d=.22, easy=.3), p.stabs([(0, .25, .9), (1.5, .25, .7), (3.5, .25, .8)], "brass", 0, -.35, (62, 67, 71), letters="BC"), p.perc("7.......7.......", "cow", -11, .6)],
    lambda p: p.menace(("tuba", "trombone"), ((0, 0, .8), (1, 0, .4), (2, 1, 1.8)), thump=((0, 1), (1, .5), (2, .9), (3, .6)), hero="horns") + [p.roll((0, 1, 2, 3, 2, 3, 1, 2), "strings", 4, .3, (55, 59, 62, 67), d=.22, easy=.3), p.roll((0, 1, 2, 1), "cello", 1, -.3, (43, 50, 55), d=.22, easy=.3), p.growl("tuba", 2)]))

BAND["ski_b_own"] = (song("ski_b_own", "A A B C A B", ("em d c b7 em d c b7", "g d em bm7 c g am b7", "em em em em am am b7 b7"),
    "e5! e5 . b4 e5 . g5 - | f#5 f#5 . d5 f#5 . a5 - | g5 g5 . e5 g5 . c6 - | b5 - a5 f#5 d#5 - . . | e5! e5 . b4 e5 . g5 - | a5 a5 . f#5 d5 . f#5 - | g5 - e5 - c5 - e5 - | d#5 - f#5 - b4! - . .",
    "c6 - g5 - e5 - g5 - | f#5 - a5 - b5! - . .",
    "d5~ - - - g5 - b5 - | a5~ - - - f#5 - d5 - | b4~ - - - e5 - g5 - | f#5~ - - - - - d5 - | e5~ - - - g5 - c6 - | b5~ - - - g5 - d5 - | c5 - e5 - a5 - c6 - | b5~ - - - f#5 - d#5 -",
    "b5! b5 b5 . g5! . e5 . | . . . . . . . . | b5! b5 b5 . e5! . g5 . | . . . . . . . . | a5 - e5 - c5 - e5 - | c6 - a5 - e5 - a5 - | f#5 - b4 - d#5 - f#5 - | a5 - f#5 - d#5 - b4 -"), (
    lambda p: [p.low([(0, "1", .4), (.75, "1", .2), (1, "5", .4), (2, "8", .4), (2.75, "5", .2), (3, "1", .4), (3.5, "a", .4)], "pick", 2, turn=[(0, "1", .4), (.5, "3", .4), (1, "5", .4), (1.5, "6", .4), (2, "8", .9)]), p.perc("8...6...8...6...", "sleigh", -9, .5), p.roll((0, 1, 2, None, 0, 2, 1, None), "pizz", -1, -.3, (59, 64, 67), .5),
               p.drums(p.beat("9.......9.......", "............r...", "................", ghost=False, crash=False, ride_in="", fills=False), -4), p.part(p.say(["b5 - g5 - e5 - . .", "e5 - g5 - b5 - . ."]), "glock", -2, .2, .8, far=True), p.props([(3.1, cuckoo(1))], [], level=-7, pan=-.3)],
    lambda p: [p.drums(p.beat("9...5...9...5...", "....8..5....8...", "7.......7......."), -1), p.stabs([(0, .25, .9), (.75, .2, .6), (1, .25, .8), (3, .25, .8)], "strings", 0, -.4, (55, 59, 64, 67)), p.comp([(0, .9, .8), (1.5, .4, .7), (2, .9, .8)], "steel", 0, .5, (0, 5))],
    lambda p: [*(lambda a, b: [p.part(a, "trumpet", 1, -.12, .35, "horn", eq=((2800, -3, 1),)), p.part(b, "trombone", 2, .2, .3, "horn"), p.part(b, "bassoon", -2, .1, .3, "horn")])(*p.trade("A", back=-12)),
               p.part(p.lead("C"), "trumpet", 1, -.1, .35, "horn"), p.part(p.lead("C", up=-12), "trombone", 0, .2, .3, "horn"), p.part(p.lead("B", up=-12), "horns", 2, -.1, .45, "horn"), p.part(p.lead("B"), "ooh", -2, .2, .5), p.part(p.lead("B", up=-12), "cello", -2, .3, .4, "fiddle")],
    lambda p: [p.roll((0, 1, 2, 3, None, None, None, None, 3, 2, 1, 0, None, None, None, None), "violin", 0, .45, (67, 71, 76, 79), .25, letters="BC"), p.reply([(1.5, "1", .3), (2, "1", .3), (2.5, "5", .3), (3, "1", .9)], "tuba", 3, 0), p.stabs([(0, .3, 1), (1.5, .3, .8), (3, .5, .9)], "trombone", 0, -.3, (55, 59, 64)), p.part(p.below(p.lead("A"), 1), "piccolo", -3, -.5, .4, "wind")],
    lambda p: p.menace(("trombone", "horns"), ((0, 0, .9), (1, 0, .4), (1.5, 0, .4), (2, 1, 1.7)), thump=((0, 1), (.75, .5), (1, .7), (2, .95), (3, .7)), hero="trumpet")))

# ---------------------------------------------------------------- the moon, second song: a disco without much gravity
BAND["moon_b_own"] = (song("moon_b_own", "A A B C A B", ("em7 am7 d7 gmaj7 cmaj7 am7 b7 b7", "cmaj7 d7 bm7 em7 cmaj7 d7 em7 em7", "em7 em7 am7 am7 cmaj7 cmaj7 b7 b7"),
    "b4! . e5 . g5~ - - - | - - e5 . c5 . a4 - | c5! . f#5 . a5~ - - - | - - f#5 . d5 . b4 - | e5! . g5 . b5~ - - - | a5 - g5 - e5 - c5 - | d#5~ - - - f#5 - - - | a5 - f#5 - d#5 - . .",
    "f#5~ - - - a5 - - - | b5 - a5 - f#5 - . .",
    "g5~ - - - - - b5 - | a5~ - - - - - c6 - | a5~ - - - f#5 - d5 - | g5~ - - - - - - - | e5 - g5 - b5 - e5 - | f#5 - a5 - c6 - f#5 - | b5~ - - - - - g5 - | e5~ - - - - - - -",
    "e5! . . e5 . . g5! . | . . . . . . . . | a5! . . a5 . . c6! . | . . . . . . . . | b5 g5 e5 g5 b5 g5 e5 g5 | c6 g5 e5 g5 c6 g5 e5 g5 | a5 f#5 d#5 f#5 a5 f#5 d#5 f#5 | b5! - - - . . . .", launch=True), (
    lambda p: [p.low([(0, "1", .4), (.5, "8", .3), (1, "1", .4), (1.5, "8", .3), (2, "1", .4), (2.5, "8", .3), (3, "5", .4), (3.5, "8", .3)], "bass", 2), p.drums(p.beat("9...9...9...9...", "................", "..6...6...6...6.", ghost=False, crash=False, ride_in="", fills=False), -2), p.stabs([(0, 1.4, .7), (1.5, 2.2, .6)], "ep", -2, -.35, (59, 62, 67, 71)),
               p.part(p.say(["b5,g5 e5,g5 b5,d6 b5,g5 e5 - . .", "c6,a5 e5,a5 c6,e6 c6,a5 e5 - . ."]), "vibes", -3, .3, .9, far=True)],
    lambda p: [p.drums(p.beat("9...9...9...9...", "....9.......9...", "7.o.7.o.7.o.7.o.", on="hat", ride_in=""), 1), p.comp([(0, .12, .7), (.5, .12, .5), (.75, .12, .8), (1.5, .12, .8), (1.75, .12, .5), (2.5, .12, .7), (2.75, .12, .8), (3.25, .12, .6), (3.5, .12, .8)], "funk", -5, .5, (2, 6), gap=.003, easy=.5), p.perc("....9.......9...", "clap", -9, -.3, .6, only="B", always=True), p.drone("slow", -3, (59, 62, 67))],
    lambda p: [p.part(p.lead("A", "C"), "saw", 0, -.1, .5, "saw", bright=-1400), p.part(p.lead("A", "C"), "vibes", -2, .25, .5), p.part(p.lead("B"), "strings", 2, .05, .5), p.part(p.lead("B", up=-12), "strings", -1, -.2, .5), p.part(p.lead("B"), "choir", -2, .2, .6, far=True)],
    lambda p: [p.roll((0, 1, 2, 3, 2, 1, 2, 3), "kalimba", 0, .5, (71, 74, 79, 83), .25, far=True), p.stabs([(0, .3, .9), (.75, .25, .8), (1.5, .3, .9), (3, .25, .8), (3.5, .3, .9)], "brass", -1, -.4, (62, 67, 71, 74)), p.perc("h..Lh.hLh..Lh.LL", {"h": "congal", "l": "congah"}, -4, -.6), p.perc("7577757775777577", "shaker", -9, .7)],
    lambda p: p.menace(("trombone", "horns"), ((0, 0, .4), (.5, 0, .4), (1.5, 0, .4), (2, 1, 1.9)), hero="horns") + [p.growl("synbass", 1, every=2, style="flat"), p.perc("h.hLh.hLh.hLhLLL", {"h": "congal", "l": "congah"}, -2, .4, always=True)] + [p.part(p.lead("B"), "choir", 0, .2, .5, far=True)]))

# ---------------------------------------------------------------- the menus: nobody's in a hurry yet
TITLE = song("title_own", "A A B A", ("g bm7 c d g em am d7", "c d bm7 em c g am d7"),
    "d5! - . b4 d5 - g5 - | f#5 - - d5 - - . . | e5! - . c5 e5 - g5 - | a5 - - f#5 - - . . | b5! - . g5 a5 - g5 - | e5 - - g5 - - . . | c5 - e5 - a5 - g5 - | f#5~ - - - d5 - . .",
    "e5 - g5 - c6 - a5 - | a5 - f#5 - d5 - . .",
    "g5 - . e5 g5 . e5 . | . . . . . . . . | f#5 - . d5 f#5 . d5 . | e5 - - - . . . . | . e5 g5 . e5 - . . | . . . . . . . . | c5 e5 . g5 . e5 c5 . | d5 - - . . . . .", None, bpm=128)


def title():
    """Starts light and grows: who sings changes with every part."""
    p = TITLE()
    at = lambda ev, *parts: [e for e in ev if int(e["b"] // 32) in parts]
    l = p.lead()
    down = lambda ev, k=12: [{**e, "n": e["n"] - k} for e in ev]
    first = lambda ev: [e for e in down(ev) if e["b"] // 4 % 4 < 2]       # the guitar asks, the marimba answers
    then = lambda ev: [e for e in down(ev) if e["b"] // 4 % 4 >= 2]
    calls = lambda e: e["b"] // 4 % 8 in (0, 4)                            # in the middle the guitar calls twice, and the mallets have the rest
    soft = lambda ev: [{**e, "v": e["v"] * .62} for e in ev]
    parts = [p.low([(0, "1", 1.3), (1.5, "1", .4), (2, "5", .9), (3.5, "a", .4)], "upright", 0, turn=[(0, "1", .9), (1, "3", .4), (1.5, "5", .4), (2, "6", .9), (3, "5", .4), (3.5, "a", .4)]), p.comp([(0, .4, .75), (1, .2, .8), (1.75, .2, .5), (2.5, .3, .7), (3, .2, .8)], "ukulele", -3, .4, (2, 6), easy=.62),
             p.drums([e for e in p.beat("9.....5.9.......", "....7.......7...", "6...5...6...5...", crash=False, fills=False) if e["b"] >= 32] + [dict(b=b * 4 + q, on=w, v=v) for b in range(8) for q, w, v in ((0, "kick", .5), (2, "kick", .4), (3, "rim", .35), *((k, "hat", (.34 if k % 1 == 0 else .24) * (1.5 if b < 2 else 1)) for k in (0, .5, 1, 1.5, 2, 2.5, 3, 3.5)))] + [dict(b=0, on="splash", v=.5)] + [dict(b=126 + q, on=w, v=v) for q, w, v in ((0, "tom", .45), (.5, "tom", .5), (1, "floor", .55), (1.25, "floor", .5), (1.5, "snare", .5), (1.75, "snare", .6))], -3), p.perc("5.3.4.3.5.3.4.3.", "shaker", -11, .6, always=True), p.stabs([(0, 3.9, .5)], "slow", -7, -.25, (55, 59, 62)),
             p.part(soft(down(at(l, 0))), "vibes", 2, -.1, .5, hot=1.6), p.part(soft(down(at(l, 0))), "marimba", -4, .15, .45, hot=1.5, eq=((2800, -8, .6),)), p.part(soft(at(l, 0)), "kalimba", -8, .1, .5, hot=1.5),
             p.part([{**e, "mark": e["mark"] + ("/" if e["len"] > .9 else "")} for e in first(at(l, 1))], "jazz", 3, -.1, .45, "guitar"), p.part(then(at(l, 1)), "marimba", 2, .2, .4), p.part(p.below(down(at(l, 1))), "slow", -6, .25, .5), p.part([e for e in at(l, 1) if e["b"] % 4 == 0], "celesta", -4, .35, .6),
             p.part([{**e, "mark": "d" if e["len"] > .9 else ""} for e in down(at(l, 2)) if calls(e)], "jazz", 1, -.05, .5, "guitar", eq=((3400, -9, .6), (1500, -3, .8))), p.part([e for e in down(at(l, 2)) if not calls(e)], "marimba", 2, .2, .45), p.part(soft(p.below(down(at(l, 2)))), "vibes", -6, .3, .5),
             p.part([e for b, t in ((1, ". . d4 f#4 a4 . f#4 ."), (3, ". . . . . b3 e4 g4"), (5, ". . d4 . g4 . b4 .")) for e in steps(t, 64 + 4 * b, .6)], "marimba", -2, .3, .45),
             p.part(at(l, 3), "whistle", 1, -.1, .5, "voice"), p.part(down(at(l, 3)), "marimba", 2, .15, .4), p.part(p.below(down(at(l, 3))), "slow", -4, .3, .5),
             p.stabs([(0, 1.4, .6), (2.5, 1.2, .6)], "organ", -6, -.3, (59, 62, 67), letters="B"), p.reply([(2, "8", .4), (2.5, "5", .4), (3, "1", .8)], "tuba", -3, .2, letters="B")]
    return {"title_own": bus(p.s, parts, -19.0)}


register(BAND)
TRACKS["title_own"] = title

if __name__ == "__main__":
    if sys.argv[1:] == ["look"]:
        for n, (piece, _) in BAND.items(): print(n, check_tune(piece()))
        print("title_own", check_tune(TITLE()))
    else: main()
