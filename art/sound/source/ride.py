"""The last ride: 34 seconds on King Kelvin's golden board. The title theme at full speed, starting with its best part.

The times come from art/map-dam/finale.md, second 7.6 of the finale is 0 here. The tempo is chosen so that everything lands by itself:
23 bars until the car leaves the dam (31.0 s), one second without breath, and the last chord on beat 95, a hair after the camera click (32.0 s)."""
import sys
from music import *

BPM = 60 * 92 / 31.0
FLY, CLICK, END = 31.0, 32.0, 34.0
FORM_CHORDS = "g em c d g b7 c d  c d g em am d g d7  g em c d  c d d7"

# bars 17 to 20: the tune once more, but it climbs on instead of turning back. Then a ladder up the wall of the dam
LAST_TUNE = "g4! . . b4 . . d5 -  | e5~ - - d5 - b4 d5 -  | g5! - f#5 e5 - c5 e5 -  | f#5! - a5 f#5 - d5 f#5 -"
LADDER = ((60, 64, 67, 72), (62, 66, 69, 74), (69, 72, 74, 78))


def ride_music(gain=-16.5):
    s = Song("ride", BPM, 24, loop=False, tail=2.2)
    ir, sp = STEREO_ROOM(), springs()
    ch = FORM_CHORDS.split()
    low, rh, ld, trem, vb, og, dr = [], [], [], [], [], [], []
    low += bassline(" ".join(ROOTS[c] for c in ch[:20]), [(0, 0, 1.4, .2), (2, 0, .45, .5), (3, 0, .8, .4), (4, 7, 1.4, .3), (6, 12, .8, .3), (7, 7, .8, .4)])
    low += bassline("c2 d2 d2", [(q, 0, .45, .35) for q in range(8)], 80)
    for k, c in enumerate(ch):
        o, wall = 4 * k, k >= 20
        if not wall:
            rh += strum(c, o, 1.0, .75) + strum(c, o + 1.5, .5, .55, True) + strum(c, o + 2.5, .7, .7) + strum(c, o + 3.5, .4, .5, True)
            dr += [dict(b=o + q, on="kick", v=v) for q, v in ((0, 1), (1.5, .5), (2, .9))]
            dr += [dict(b=o + q, on="snare", v=v) for q, v in ((1, .9), (1.5, .45), (3, 1))]
            dr += [dict(b=o + q * .5, on="ride" if 8 <= k < 16 else "hat", v=.8 if q % 2 == 0 else .5) for q in range(8)]
            dr += [dict(b=o + q, on="tamb", v=.6) for q in (1, 3)]
            if k % 2 or k >= 16: dr += [dict(b=o + q, on="clap", v=.85) for q in (1, 1.5, 3)]
        else:                                                      # cracks in the wall: faster and faster
            rh += [e for q in range(8) for e in strum(c, o + q * .5, .3, .5 + .02 * q + .08 * (k - 20))]
            dr += [dict(b=o + q, on="kick", v=.95) for q in range(4)]
            step = (.5, .5, .25)[k - 20]
            n = int(4 / step)
            dr += [dict(b=o + q * step, on="snare" if (q // 2) % 2 == 0 or k == 22 else "tom", m=(9, 7, 5, 2)[q % 4], v=.35 + .12 * (k - 20) + .35 * q / n) for q in range(n)]
        if 8 <= k < 20: og += [dict(b=o, n=n + (12 if n < 60 else 0), len=3.7, v=.5) for n in [x for x in SHAPES[c] if x][-3:]]
    for at in (28, 60): dr += [dict(b=at + 2 + q * .25, on="tom", m=[9, 9, 5, 5, 2, 2, 0, -3][q], v=.55 + .05 * q) for q in range(8)]
    dr += [dict(b=b, on="crash", v=v) for b, v in ((0, 1), (32, .85), (64, .95), (80, .7))]
    ld += tune(TITLE_TUNE, v=.9) + tune(TITLE_MIDDLE, at=32, v=.85) + tune(LAST_TUNE, at=64, v=.95)
    for k, notes in enumerate(LADDER):                             # every rung is picked four times
        for q in range(16): trem.append(dict(b=80 + 4 * k + q * .25, n=notes[q // 4], len=.25, v=(.85 if q % 2 == 0 else .65) + .04 * k))
    vb += [{**e, "n": e["n"] + 12 if e["n"] < 72 else e["n"]} for e in tune(TITLE_TUNE, v=.45)] + tune(TITLE_MIDDLE, at=32, v=.6)
    vb += tune(LAST_TUNE, at=64, v=.55)
    # ... and the postcard: one chord with everything
    rh += strum("g", 95, 4.5, 1, gap=.016)
    low += [dict(b=95, n=31, len=4.5, v=1)]
    dr += [dict(b=95, on="crash", v=1), dict(b=95, on="kick", v=1)]
    vb += [dict(b=95 + .22 * q, n=n, len=3, v=.75 - .05 * q) for q, n in enumerate((67, 71, 74, 79, 83, 86, 91))]
    end = [dict(b=95, n=n, len=5, v=.9, bend=[(0, 0), (.45, 0), (.7, -.6), (.95, .1), (1.2, -.6), (1.5, 0)]) for n in (79,)]
    ev = sorted(ld + trem + end, key=lambda e: e["b"])
    parts = [
        place(amp(s.strings(ev, soft=.34, ring=3.6, damp=.26, pick=.13, pickup=.18), 1.5, 1.5, 4400), -.12, .8, sp, .74),
        place(amp(chords(s, rh, soft=.32, ring=1.9, damp=.24), 1.3), .5, .5, sp, .42), place(bass(s, low), 0, gain=.95),
        place(s.hits(vb, lambda e: vibes(e["n"], 1.6, e["v"])), .3, .5, ir, .7),
        place(s.hits(og, lambda e: organ(e["n"], e["len"] * s.beat, e["v"])), -.5, .3, ir, .32), *kit(s, dr, ir, SEATS)]
    x = hp(sum(parts), 42)[:secs(END)]
    t = np.arange(len(x)) / SR
    x *= np.interp(t, [0, FLY + .02, FLY + .40, 95 * s.beat - .012, 95 * s.beat - .010, END - .9, END], [1, 1, .06, .02, 1, 1, 0])[:, None]      # it holds its breath
    x *= db(gain - integrated(x))
    return limit(x, -3.0)


if __name__ == "__main__":
    quiet()
    x = ride_music()
    save("music/music_ride.wav", x)
    beat = 60 / BPM
    print(f"{len(x) / SR:.3f} s, {integrated(x):.1f} LUFS, peak {true_peak(x):.1f}, last chord at {95 * beat:.3f} s")
    for a, b, w in ((0, 8, "tune"), (8, 16, "middle"), (16, 20, "tune again"), (20, 23, "the wall")):
        print(f"{w:12}{a * 4 * beat:5.1f} s {integrated(x[secs(a * 4 * beat):secs(b * 4 * beat)]):6.1f} LUFS")
    print("breath", " ".join(f"{20 * np.log10(np.sqrt(np.mean(x[secs(q):secs(q + .1)] ** 2)) + 1e-6):.0f}" for q in np.arange(30.8, 32.4, .1)))
