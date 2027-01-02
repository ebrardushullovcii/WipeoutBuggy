"""The band of the game's own songs, which can stand in for every song from Flow Music: recorded instruments (recorded.py) play melodies
written for this game. Same frame as all the maps' music, so the game's rules stay as they are: 160 beats a minute, 48 bars, 72.0 s,
five layers, and the notes of E minor or G major.

Nobody mixes by ear here: part() brings every player to a loudness of its own, measured the way radio stations do it."""
import functools
from music import *
import band
from places_band import Piece, register, main, top, root, NAMES, GAIN
from recorded import note

band.SHAPES.setdefault("f", (41, 48, 53, 57, 60, 65))
band.SHAPES.update({"d9": (None, 45, 54, 57, 60, 64), "e5": (40, 47, 52, None, 59, 64), "em9": (40, 47, 50, 55, 59, 66), "c6": (None, 48, 52, 57, 60, 64), "bm7": (None, 47, 50, 57, 59, 66)})
import places_band
places_band.GAIN = (-25.0, -24.5, -21.5, -27.0, -25.5)            # the tune stands in front. The first blind test said that drums and the boss covered it
places_band.ROOT.update({"d9": "d2", "e5": "e2", "em9": "e2", "c6": "c2", "bm7": "b1", "f": "f2"})

KIT, BRUSH, JAZZ, POWER = (128, 0), (128, 40), (128, 32), (128, 16)
I = {k: (0, v) for k, v in dict(piano=1, honky=3, ep=4, harpsi=6, clav=7, celesta=8, glock=9, musicbox=10, vibes=11, marimba=12, xylo=13, bells=14, organ=16, rock=18, harmonica=22,
     nylon=24, steel=25, jazz=26, clean=27, muted=28, crunch=29, dist=30, upright=32, bass=33, pick=34, fretless=35, slap=36, synbass=38, violin=40, cello=42, tremolo=44, pizz=45, harp=46,
     timpani=47, strings=48, slow=49, synstr=50, choir=52, ooh=53, trumpet=56, trombone=57, tuba=58, mute=59, horns=60, brass=61, sop=64, alto=65, tenor=66, bari=67, oboe=68, bassoon=70,
     clarinet=71, piccolo=72, flute=73, recorder=74, pan=75, bottle=76, whistle=78, ocarina=79, saw=81, pad=89, space=91, banjo=105, kalimba=108, fiddle=110, steeldrum=114, taiko=116).items()}
I.update(accordion=(8, 21), ukulele=(8, 24), twelve=(8, 25), funk=(8, 28), mandolin=(16, 25), temple=(1, 115))
DRUM = dict(kick=36, snare=38, rim=37, hat=42, pedal=44, open=46, low=41, floor=43, mid=45, tom=47, high=50, crash=49, crash2=57, ride=51, bell=53, tamb=54, cow=56, bongoh=60, bongol=61,
            congam=62, congah=63, congal=64, timbh=65, timbl=66, agogoh=67, agogol=68, cabasa=69, maracas=70, guiro=73, guirol=74, claves=75, blockh=76, blockl=77, tri=81, clap=39, shaker=82,
            sleigh=83, cast=85, splash=55, china=52, sticks=31)
FAMILY = dict(kick="kick", snare="snare", rim="snare", low="toms", floor="toms", mid="toms", tom="toms", high="toms")
SCALE = {0, 2, 4, 6, 7, 9, 11}                                     # G major and E minor
SCALE_F = {0, 2, 4, 5, 7, 9, 11}


@njit(cache=True)
def _squeeze(p, a, r):
    e, out = 0.0, np.empty_like(p)
    for k in range(len(p)):
        e += (p[k] - e) * (a if p[k] > e else r)
        out[k] = e
    return out


def squeeze(x, over=-6.0, ratio=3.0, rise=.006, fall=.12):
    """A compressor. over: dB above the part's own average."""
    p = (x ** 2).mean(axis=1)
    e = _squeeze(p, 1 - np.exp(-1 / (rise * SR)), 1 - np.exp(-1 / (fall * SR)))
    lim = np.mean(p[p > p.max() * 1e-5]) * 10 ** (over / 10)
    return x * (np.maximum(e / lim, 1) ** (-(1 - 1 / ratio) / 2))[:, None]


def steps(text, at=0.0, v=.8, step=.5):
    """Like tune(), and 'a4,b4' puts several notes into one step."""
    out, b = [], at
    for w in text.replace("|", " ").split():
        for q in w.split(","):
            s = step / len(w.split(","))
            if q == "-": out[-1]["len"] += s
            elif q != ".":
                name = q.rstrip("!~/*^")
                m = q[len(name):]
                out.append(dict(b=b, n=midi(name), len=s * .96, v=v * (1.18 if "!" in m else 1), mark=m))
            b += s
    return out


def bend(e, d, style):
    """What a player does to a note: falls into it, shakes it once it has settled, slides up to it. In cents."""
    scoop, t, depth, rate, late = dict(guitar=(-14, .03, 16, 5.4, .16), voice=(-70, .05, 26, 5.3, .18), horn=(-45, .035, 15, 5.6, .22), fiddle=(-60, .045, 24, 6.0, .14), harp=(-90, .07, 22, 5.5, .15),
                                       wind=(-25, .03, 14, 5.2, .2), saw=(-20, .03, 30, 6.0, .1), flat=(0, .03, 0, 5, .2))[style]
    k = np.linspace(0, d, max(8, int(d * 200)))
    q = np.random.default_rng(e.get("id", 0) * 13 + 5)             # nobody shakes two notes alike
    depth, rate, late, scoop = depth * q.uniform(.35, 1.35), rate * q.uniform(.9, 1.08), late * q.uniform(.8, 1.9), scoop * q.uniform(.3, 1.5)
    if "/" in e.get("mark", ""): scoop, t = -200, .075
    t = min(t, d * .14)                                            # a short note has no time for a long slide, it would stay flat
    if "~" in e.get("mark", ""): depth *= 1.5
    if "v" in e.get("mark", ""): scoop, depth, sink = 0, 0, -900 * np.clip((k / d - .4) / .6, 0, 1) ** 1.6    # falls off the end of the note
    elif "d" in e.get("mark", ""): scoop, depth, sink = 0, depth * .5, -180 * np.clip((k / d - .7) / .3, 0, 1) ** 2    # sighs at the end of the note
    else: sink = 0
    return sink + scoop * np.exp(-k / t) + depth * np.clip((k - late) / .2, 0, 1) * np.sin(TAU * rate * k + e.get("id", 0))


@functools.lru_cache(500)
def plain(where, n, d, v, i, bright, let):
    return note(where, n, d, v, i, None, bright, let)


def spring_tank():
    """The springs in the guitar's amplifier. They take half a minute, so they're kept."""
    path = os.path.join(ROOT, "work", "springs.npy")
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        mine = f"{path}.{os.getpid()}.npy"
        np.save(mine, springs())
        os.replace(mine, path)
    return np.load(path)


def round_off(x, hot):
    """Takes the sharp tips off drums, as tape does it. hot: how far the highest one goes into it."""
    k = np.abs(x).max() / hot + 1e-9
    return np.tanh(x / k) * k


class Live(Piece):
    def __init__(self, name, form, chords, tune_, swing=0.0, scale=SCALE, kit=KIT, wet=.5, bpm=160, launch=False):
        self.name, self.form, self.ch, self.text = name, form.split(), {l: c.split() for l, c in chords.items()}, tune_
        for l in self.ch:
            assert len(self.ch[l]) == 8, (name, l)
            for t in tune_[l]:
                b = [len(q.split()) for q in t.replace("\n", "|").split("|") if q.strip()]
                assert b == [8] * 8, (name, l, b)
        self.N = 8 * len(self.form)
        self.s, self.swing, self.scale, self.set = Song(name, bpm, self.N), swing, scale, kit
        self.ir, self.sp, self.big = hall("stage" + name[6:8], .55, 7500), spring_tank(), hall("far", 1.5, 5200)
        self.wet, self.turn = wet, 0
        self.launch = launch                                       # a drum run into the tune and a long one into the part where the boss may come
        if launch: self.gain = (*places_band.GAIN[:4], -23.3)

    def lead(self, *letters, up=0, v=.8):
        ev = self.over(lambda l, at, n: steps(self.text[l][min(n % 2, len(self.text[l]) - 1)], at, v) if not letters or l in letters else [])
        return [{**e, "n": e["n"] + up} for e in ev]

    def chord(self, b):
        k = int((b % (4 * self.N)) // 4)
        return self.ch[self.form[k // 8]][k % 8]

    # ---- playing
    def part(self, ev, who, level=0.0, pan=0.0, wet=.35, style=None, let=None, bright=0, far=False, eq=(), low=0, amp_=None, width=.5, glue=True, hold=1.0, tight=1.0, hot=0):
        """Every note of one player. level: loudness against the others in this layer, in dB. amp_: how hot the amplifier is."""
        where, s = I[who] if isinstance(who, str) else who, self.s
        out = np.zeros((s.len, 2))
        if self.swing: ev = [{**e, "late": e.get("late", 0) + self.swing * s.beat * (1 if abs(e["b"] % 1 - .5) < .01 else .5 if abs(e["b"] % .5 - .25) < .01 else 0)} for e in ev]
        if style and ev:                                           # a phrase rises with its notes, and short notes before a rest are really short
            mid, ev = np.mean([e["n"] for e in ev]), sorted(ev, key=lambda e: e["b"])
            after = [b["b"] - a["b"] for a, b in zip(ev, ev[1:])] + [4]
            ev = [{**e, "v": e["v"] * (1 + .012 * (e["n"] - mid)) * (.9 if e["b"] % 1 else 1), "len": e["len"] * (.62 if e["len"] <= .5 and g > .75 else .8 if e["len"] <= .5 and g <= .5 and round(e["b"] * 2) % 3 == 2 else 1)} for e, g in zip(ev, after)]
        for e in s.times(ev):
            r = np.random.default_rng(e["id"] * 7 + 3)
            d = max(.05, e["len"] * s.beat * hold * tight)
            v = round(float(np.clip(e["v"] * r.normal(1, .05), .08, 1)), 2)
            x = note(where, e["n"], d, v, e["id"], bend(e, d, style), bright, let) if style else plain(where, e["n"], round(d, 2), round(v / .04) * .04, e["id"] % 4, bright, let)
            i = secs(e["t"] - s.start)
            k = min(len(x), s.len - i)
            if k > 0: out[i:i + k] += x[:k]
        m = out.mean(axis=1)
        side = (out - m[:, None]) * width
        if amp_:
            ref = np.sqrt(np.mean(m[np.abs(m) > 1e-5] ** 2)) + 1e-9
            m = lp(hp(np.tanh(hp(m, 120) / ref * amp_) + .25 * np.tanh(peak_eq(m, 900, 5, .8) / ref * amp_ * 1.6), 90), 3900, 2)
            side = side * 0
        if low: m, side = hp(m, low), hp(side, low)
        for f, g, q in eq: m = peak_eq(m, f, g, q)
        a = (pan + 1) * np.pi / 4
        y = np.stack([m * np.cos(a), m * np.sin(a)], axis=1) * 1.414 + side
        return self.level(y, level, wet, self.sp if amp_ else self.big if far else self.ir, glue, hot)

    def level(self, y, level, wet, ir, glue=True, hot=0):
        if not np.any(y): return y
        if glue: y = squeeze(y)
        if hot: y = round_off(y, hot)
        if wet:
            m = y.mean(axis=1)
            y = y + wet * np.stack([signal.fftconvolve(hp(m, 180), ir[:, c])[:len(m)] for c in range(2)], axis=1)
        return y * db(-20 + level - integrated(self.s.cut(y)))

    def drums(self, ev, level=0.0, wet=.22, kit=None, mix=None):
        """ev: on, b, v. Each family of drums gets its own level, so a busy hat never buries the snare."""
        mix = {**dict(kick=0, snare=-2.5, toms=-6, rest=-10), **(mix or {})}
        fam = {}
        for e in ev: fam.setdefault(FAMILY.get(e["on"], "rest"), []).append({**e, "n": DRUM[e["on"]], "len": e.get("len", .22 if e["on"] in ("hat", "pedal") else 1.2)})
        out = 0
        for f, es in fam.items():
            out = out + self.part(es, kit or self.set, mix[f], 0, dict(kick=.05, snare=wet * 1.5, toms=wet).get(f, wet * .6), width=1.0, glue=f != "rest", hot=dict(kick=2.6, snare=2.6, toms=2.2).get(f, 1.6), eq=dict(kick=((62, 3, 1.0), (350, -4, 1.0), (3200, 4, 1.0)), snare=((210, 2, 1.0), (4200, 3, .8)), rest=((400, -4, .7),)).get(f, ()))
        return out * db(level)

    def perc(self, text, on, level=0.0, pan=0.0, wet=.25, step=.25, hold=True, kit=KIT, only=None, always=False, **k):
        """A small drum, as text. on: one name, or a name for each character such as h=bongoh. Small drums take turns, four bars each, so none of them rattles on for minutes."""
        self.turn += 1
        ev = []
        t = text.replace(" ", "").replace("|", "")
        names = on if isinstance(on, dict) else None
        for b in range(self.N):
            l, kk = self.form[b // 8], b % 8
            if (hold and self.hold(l, kk)) or (only and l not in only) or (not always and (b // 4 + self.turn) % 2): continue
            bar = t[(b * 16) % len(t):][:int(4 / step)] if len(t) > 4 / step else t
            for q, c in enumerate(bar):
                if c == ".": continue
                if names:
                    if c.lower() in names: ev.append(dict(b=4 * b + q * step, n=DRUM[names[c.lower()]], v=.85 if c.isupper() else .55, len=.8))
                else: ev.append(dict(b=4 * b + q * step, n=DRUM[on], v=int(c) / 9 * .9, len=.8))
        return self.part(ev, kit, level, pan, wet, width=.3, **k)

    # ---- what the band can do
    def beat(self, kick_, snare_, cym_, on="hat", ghost=True, letters=None, crash=True, fills=True, ride_in="B", other=None):
        """Sixteenths as text. The cymbal changes in the chorus, every fourth bar has a small turn, every eighth a fill, no two of them alike."""
        ev = []
        for b in range(self.N):
            l, k = self.form[b // 8], b % 8
            o = 4 * b
            if k == 0 and crash and l != "A": ev.append(dict(b=o, on="crash" if b // 8 % 2 == 0 else "crash2", v=.6))
            if self.hold(l, k): continue
            if l == "C" and k < 4 and self.stops:
                ev += [dict(b=o + q, on=w, v=v) for q, w, v in self.stops]
                continue
            kk, ss, cc = (other[l] if other and l in other else (kick_, snare_, cym_))
            big = k == 7 and fills and self.form[(b // 8 + 1) % len(self.form)] != "A"    # a real fill only leads into another part
            go, pick_up = self.launch and k == 7 and l == "C", self.launch and k == 7 and l == "A" and self.form[(b // 8 + 1) % len(self.form)] == "A"
            if k == 0 and self.launch and crash and l == "A" and self.form[b // 8 - 1] == "C": ev.append(dict(b=o, on="crash", v=.8))
            half = 0 if go else 8 if big or pick_up else 16
            c_on = "ride" if l in ride_in and on in ("hat", "open") else on
            for text, name in ((kk, "kick"), (ss, "snare"), (cc, c_on)):
                for q, x in enumerate(text[:half]):
                    if x == ".": continue
                    nm = name
                    if x == "r": nm, x = "rim", "8"
                    if x == "o": nm, x = "open", "6"
                    if name == "kick" and k == 0 and q == 0: x = "9"
                    ev.append(dict(b=o + q * .25, on=nm, v=int(x) / 9 * (1 if name != c_on else .88 + .12 * (q % 4 == 0)), len=.45 if nm == "open" else .22 if nm == "hat" else 1.2))
            if ghost and k % 2 == 1 and k != 7: ev.append(dict(b=o + 3.75, on="snare", v=.26))
            if go: ev += self.run_up(o)
            elif pick_up: ev += [dict(b=o + 2, on="kick", v=.7), dict(b=o + 3, on="kick", v=.7)] + [dict(b=o + 2 + q, on=w, v=v) for q, w, v in ((0, "snare", .5), (.5, "snare", .55), (.75, "snare", .6), (1, "high", .7), (1.25, "tom", .7), (1.5, "floor", .8), (1.75, "floor", .85))]
            elif big: ev += self.fill_(o, b // 8)
        return ev
    stops = ((0, "kick", .95), (0, "crash", .6), (1.5, "snare", .8), (3, "kick", .9), (3, "snare", .8))

    def run_up(self, o):
        """One bar that gets faster and louder, for the moment before something big."""
        at = [(0, "floor"), (.5, "floor"), (1, "tom"), (1.25, "tom"), (1.5, "snare"), (1.75, "snare")] + [(2 + q * .25, w) for q, w in enumerate("snare snare high high".split())] + [(3 + q * .125, w) for q, w in enumerate("snare snare snare snare tom tom floor floor".split())]
        return [dict(b=o + q, on=w, v=min(.95, .4 + .15 * q)) for q, w in at] + [dict(b=o + q, on="kick", v=.6 + .08 * q) for q in range(4)]

    def ease(self, ev, much, leave=.14):
        """Nobody strikes forty chords alike: each stroke gets a strength of its own, and a few are left out. much: 0 to 1."""
        if not much: return ev
        out = []
        for e in ev:
            q = np.random.default_rng(int(round(e["b"] * 16)) * 31 + 7)
            a, skip = q.uniform(1 - much, 1), q.uniform() < leave and e["b"] % 16 >= 1
            if not skip: out.append({**e, "v": e["v"] * a})
        return out

    def fill_(self, o, which):
        f = (("snare snare high high tom tom floor floor", 1), ("snare . snare snare tom . floor floor", 1), ("high high high tom tom tom floor floor", 1),
             ("snare snare snare snare snare snare snare snare", .5), ("floor . tom . high . snare snare", 1), ("snare tom snare tom snare floor snare floor", 1))[which % 6]
        return [dict(b=o + 2 + q * .25, on=w, v=.45 + .05 * q) for q, w in enumerate(f[0].split()) if w != "."] + [dict(b=o + 2 + q, on="kick", v=.7) for q in (0, 1)]

    def low(self, line, who="bass", level=0.0, turn=None, soft=None, stop=((0, "1", .9), (1.5, "1", .4), (3, "1", .8)), eq=((75, 4, .8), (800, 2, 1.0)), **k):
        """turn: another line for every fourth bar, where the bass has its say. soft: one for the bars where the band stops. line: (beat, which note, length[, strength]). Notes: 1 3 5 6 8 of the chord, a for a step towards the next root, x for a dead string."""
        ev = []
        for b in range(self.N):
            l, kk, c = self.form[b // 8], b % 8, self.ch[self.form[b // 8]][b % 8]
            if self.hold(l, kk) and not soft: continue
            r, nx = root(c), root(self.chord(4 * b + 4))
            pcs = [x % 12 for x in band.SHAPES[c] if x]
            third = 3 if (r + 3) % 12 in pcs else 4
            rows = soft if self.hold(l, kk) else stop if l == "C" and kk < 4 else turn if turn and kk % 4 == 3 else line[l] if isinstance(line, dict) else line
            for q, w, d, *v in rows:
                if w == "a":
                    n = min((x for x in range(nx - 2, nx + 3) if x != nx and (x % 12 in self.scale or x == nx - 1)), key=lambda x: abs(x - (r + nx) / 2) + .1 * (x > nx))
                else: n = r + {"1": 0, "3": third, "5": 7 if r < 45 else -5, "6": 9 if r < 43 else -3, "8": 12, "x": 0}[w]
                if n < 38 and w != "1": n += 12
                ev.append(dict(b=4 * b + q, n=n, len=.1 if w == "x" else d * .94, v=(v[0] if v else .86 if q == 0 else .76) * (.5 if w == "x" else 1)))
        return self.part(ev, who, level, 0, .04, eq=eq, width=.1, low=34, let=.06, **k)

    def comp(self, hits, who, level=0.0, pan=.4, pick=(2, 6), up=0, gap=.008, stop=None, letters=None, easy=0, **k):
        """Chords on a guitar. hits: (beat, length, strength), strokes between the beats go upwards."""
        ev = []
        for b in range(self.N):
            l, kk = self.form[b // 8], b % 8
            if self.hold(l, kk) or (letters and l not in letters): continue
            c = self.ch[l][kk]
            hs = stop if stop and l == "C" and kk < 4 else hits[l] if isinstance(hits, dict) else hits
            for q, d, v in hs:
                ev += [{**e, "n": e["n"] + up} for e in strum(c, 4 * b + q, d, v, q % 1 > 0, gap, pick)]
        return self.part(self.ease(ev, easy), who, level, pan, **{**dict(wet=.3, let=.12), **k})

    def near(self, want, k=3, lo=55, hi=76):
        """Chords that move as little as possible from one to the next, as singers would do it. Gives the notes for each bar."""
        out, last = [], want
        for b in range(self.N):
            pcs = [x % 12 for x in top(self.chord(4 * b), 4)][-4:]
            pcs = list(dict.fromkeys(pcs))[:4]
            pick = []
            for w in last:
                n = min((x for x in range(lo, hi) if x % 12 in pcs and x not in pick), key=lambda x: (abs(x - w), x))
                pick.append(n)
            out.append(sorted(pick))
            last = [round(.7 * a + .3 * w) for a, w in zip(sorted(pick), want)]
        return out

    def stabs(self, hits, who, level=0.0, pan=-.4, want=(59, 64, 67), letters=None, easy=0, **k):
        """Chords of horns or keys with good manners between them."""
        v_ = self.near(want, lo=min(want) - 7, hi=max(want) + 8)
        ev = []
        for b in range(self.N):
            l, kk = self.form[b // 8], b % 8
            if self.hold(l, kk) or (letters and l not in letters): continue
            hs = hits[l] if isinstance(hits, dict) else hits
            if isinstance(hs, list) and hs and isinstance(hs[0], list): hs = hs[b % len(hs)]    # a list of bars, which take turns
            for q, d, v in hs: ev += [dict(b=4 * b + q, n=n, len=d, v=v * (1 - .04 * j), late=.004 * j) for j, n in enumerate(v_[b])]
        return self.part(self.ease(ev, easy), who, level, pan, **k)

    def roll(self, pattern, who, level=0.0, pan=.45, want=(67, 71, 74, 79), step=.25, letters=None, v=.72, d=None, easy=0, **k):
        """Broken chords. pattern: numbers into the chord, None rests."""
        v_ = self.near(want, lo=min(want) - 6, hi=max(want) + 7)
        ev = [dict(b=4 * b + q * step, n=v_[b][pattern[q % len(pattern)]], len=(d or step) * .95, v=v * (1 if q % 4 == 0 else .74 + .1 * (q % 2 == 0)))
              for b in range(self.N) if not self.hold(self.form[b // 8], b % 8) and (not letters or self.form[b // 8] in letters) for q in range(int(4 / step)) if pattern[q % len(pattern)] is not None]
        return self.part(self.ease(ev, easy, .06), who, level, pan, **k)

    def below(self, ev, k=1, gap=3):
        """Second voices: the next notes of the chord under the tune."""
        out = []
        for e in ev:
            pcs = [x % 12 for x in band.SHAPES[self.chord(e["b"])] if x]
            n = e["n"]
            for _ in range(k):
                n = next(x for x in range(n - gap, n - 14, -1) if x % 12 in pcs)
                gap_ = 3
            out.append({**e, "n": n, "v": e["v"] * .85})
        return out

    def say(self, ev):
        """Answers in the bars where the band stops: text for one bar, one line for each such bar in turn."""
        out, k = [], 0
        for b in range(self.N):
            if not self.hold(self.form[b // 8], b % 8): continue
            out += steps(ev[k % len(ev)], 4 * b, .85)
            k += 1
        return out

    def drone(self, who, level, want=(52, 59, 64), letters=None, **k):
        """Long chords."""
        return self.stabs([(0, 3.9, .7)], who, level, want=want, letters=letters, **k)

    def trade(self, *letters, up=0, back=0, every=2):
        """One tune for two players: the first has two bars, the other answers. back: how far the answer moves, in half tones."""
        ev = self.lead(*letters, up=up)
        say_ = lambda e: int(e["b"] // 4) // every % 2
        return [e for e in ev if not say_(e)], [{**e, "n": e["n"] - up + back} for e in ev if say_(e)]

    def reply(self, text, who, level=0.0, pan=0.0, bars=(3,), letters=None, **k):
        """Somebody low who comments, in every fourth bar. text: beat, note of the chord, length."""
        ev = []
        for b in range(self.N):
            l, kk = self.form[b // 8], b % 8
            if kk % 4 not in bars or self.hold(l, kk) or (letters and l not in letters): continue
            r = root(self.chord(4 * b))
            ev += [dict(b=4 * b + q, n=r + {"1": 0, "5": 7, "8": 12, "u": 10 if self.chord(4 * b) != "g" else 9}[w], len=d, v=.9) for q, w, d in text]
        return self.part(ev, who, level, pan, **k)

    def props(self, *bars, level=0.0, pan=0.0, wet=.3):
        """Things that aren't instruments, in the bars where the band stops. Each bar: [(beat, sound)]."""
        out, k = np.zeros((self.s.len, 2)), 0
        for b in range(self.N):
            if not self.hold(self.form[b // 8], b % 8): continue
            for q, x in bars[k % len(bars)]:
                i = secs((4 * b + q) * self.s.beat - self.s.start)
                m = min(len(x), self.s.len - i)
                out[i:i + m] += x[:m, None]
            k += 1
        a = (pan + 1) * np.pi / 4
        return self.level(out * np.array([np.cos(a), np.sin(a)]) * 1.414, level, wet, self.ir, glue=False)

    # ---- the boss
    def menace(self, who=("trombone", "horns"), steps_=((0, 0, 1.4), (1.5, 0, .45), (2, 1, 1.8)), level=0.0, thump=((0, 1), (1.5, .6), (2, .9), (3, .65)), low=None, extra="timpani", hero="trombone", up=-12):
        """The boss gets a word in, and the tune stays: low brass blows a hit at the start of a bar and its whole line only in every second one, big drums
        below, and hero plays the song's own tune an octave lower, so that everybody still knows which song this is."""
        ev, last, th = [], 52, []
        for b in range(self.N):
            l, k = self.form[b // 8], b % 8
            pcs = [x % 12 for x in band.SHAPES[self.chord(4 * b)] if x]
            def pick(w): return min((x for x in range(43, 63) if x % 12 in pcs), key=lambda x: (abs(x - w), x))
            a = pick(last + (3 if k % 4 == 1 else -2 if k % 4 == 3 else 0))
            z = pick(a + (7 if k % 4 == 3 else 4))
            last = min(max(a, 47), 57)
            if self.hold(l, k): continue
            if k % 2: ev += [dict(b=4 * b + q, n=(a, z)[w], len=d * .9, v=.92) for q, w, d in steps_]
            else: ev.append(dict(b=4 * b, n=a, len=.6, v=.95))
            th += [dict(b=4 * b + q, n=41, v=v, len=1.0) for q, v in (thump if k % 2 else ((0, 1),))]
        out = [self.part(ev, who[0], level, -.3, .3, "horn", eq=((300, -3, .8),)), self.part([{**e, "n": e["n"] + 12} for e in ev], who[1], level - 4, .35, .5, "horn", far=True)]
        out.append(self.part([{**e, "n": e["n"] - 12} for e in ev], "tuba", level - 4, 0, .1))
        if self.launch:                                            # the floor moves: the lowest notes of the whole song belong to the boss
            out.append(self.part([dict(b=4 * b + q, n=root(self.chord(4 * b)) - (12 if root(self.chord(4 * b)) > 43 else 0), len=d, v=v) for b in range(self.N) if not self.hold(self.form[b // 8], b % 8) for q, d, v in ((0, 1.8, 1), (2, .9, .85), (3, .9, .9))], "synbass", level + 2, 0, 0, eq=((70, 5, .8), (900, -8, .7)), width=0))
        if hero: out += [self.part(self.lead(up=up), hero, level + 2, .05, .3, "horn", eq=((1800, 3, .8),)), self.part(self.lead(up=up), "horns", level - 3, -.15, .4, "horn")]
        if low: out.append(self.part([{**e, "n": e["n"] - 12, "len": .4} for e in ev], "muted", level - 7, .45, .2, amp_=2.2, let=.05))
        out.append(self.part(th, "taiko", level - (1 if self.launch else 5), .05, .2, low=30 if self.launch else 45))
        if extra: out.append(self.part([{**e, "n": root(self.chord(e["b"])), "v": e["v"] * .9} for e in th], extra, level - 7, -.1, .25))
        return out


    def growl(self, who, level=0.0, every=4, deep=0, pan=0.0, **k):
        """The boss clears its throat: one huge low note that falls off at the end, and then room."""
        ev = []
        for b in range(0, self.N, every):
            if self.hold(self.form[b // 8], b % 8): continue
            n = root(self.chord(4 * b)) + deep
            ev += [dict(b=4 * b, n=n + q, len=2.7, v=1, mark="v") for q in (0, 7, 12)]
        return self.part(ev, who, level, pan, **{**dict(style="horn", wet=.4), **k})


def check_tune(p):
    """Notes on a strong beat that don't belong to their chord, for the writer to look at."""
    out = []
    for e in p.lead():
        if e["b"] % 2 == 0 and e["len"] >= .4 and e["n"] % 12 not in [x % 12 for x in band.SHAPES[p.chord(e["b"])] if x]:
            out.append((p.form[int(e["b"] // 32)], int(e["b"] % 32 // 4) + 1, e["b"] % 4, e["n"], p.chord(e["b"])))
    return sorted(set(out))
