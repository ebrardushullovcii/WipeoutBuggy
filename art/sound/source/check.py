"""Measures every file and compares it with how such a sound behaves in real life.
python check.py [name ...]          all checks, or only some sounds
python check.py music [name ...]    checks the music
python check.py sheets [name ...]   draws work/sheets/*.png instead"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
from core import *
import library as effects

# What the real thing measures like: length in s, brightness (spectral centroid in Hz),
# time to the loudest moment in s, time to fall 20 dB after it in s.
# Two takes of the same noise with identical settings differ by about 1.4 dB in alike().
REAL = {
    "personal_wave":         ((.7, 1.2), (180, 900), (.10, .40), (.25, 1.0), "a small wave: slow swell, dark, no edge"),
    "personal_wave_big":     ((.9, 1.6), (150, 900), (.12, .75), (.2, 1.2), "a small wave: slow swell, dark, no edge"),
    "surfer_bonk":           ((.06, .30), (250, 1300), (0, .02), (.02, .16), "coconut or wood block: 400 to 1200 Hz, gone in 0.1 s"),
    "surfer_slide":          ((.3, .8), (500, 2200), (.03, .5), (.02, .5), "wet skin or rubber: a rising squeak"),
    "surfer_wipeout":        ((.4, 1.0), (350, 2200), (0, .12), (.08, .7), "body into water: slap, plop, 0.5 s of drops"),
    "surfer_voice_hurt":     ((.10, .35), (500, 2200), (0, .20), (.02, .3), "a child's shout: energy in 500 to 2500 Hz"),
    "surfer_voice_wipeout":  ((.5, .95), (500, 2200), (0, .6), (.05, .8), "a child's shout"),
    "surfer_voice_cheer":    ((.2, .75), (400, 2300), (0, .55), (.02, .6), "a child's shout"),
    "surfer_voice_cold":     ((.35, .8), (350, 2000), (0, .5), (.02, .6), "a lip trill at 20 to 26 Hz"),
    "cannon_shot":           ((.4, .9), (90, 1500), (0, .06), (.08, .6), "a big pneumatic thump, then rushing water"),
    "cannon_splash":         ((.6, 1.1), (300, 2000), (0, .15), (.1, .9), "a bucket hitting the ground"),
    "cannon_wave":           ((1.3, 2.3), (150, 1100), (.2, 1.1), (.2, 1.5), "a breaking wave: 1 to 2 s, mostly under 1 kHz"),
    "cannon_jet":            ((.3, .8), (500, 3200), (0, .20), (.1, .6), "a pressure washer burst: 1 to 4 kHz hiss"),
    "cannon_flood":          ((4, 6.5), (60, 1100), (.6, 2.6), (.8, 5), "a flood: deep rumble under a broad roar"),
    "freezer_breath":        ((.5, 1.1), (500, 2600), (.05, .4), (.2, .9), "blowing air: a soft moving band"),
    "freezer_freeze":        ((.4, .8), (900, 3800), (.15, .45), (.03, .4), "crackling ice, ending in a clink"),
    "freezer_shatter":       ((.3, .9), (400, 3500), (0, .08), (.05, .5), "ice breaking: crack, then pieces under 5 kHz"),
    "freezer_snowball_hit":  ((.3, .9), (70, 1200), (0, .06), (.06, .5), "packed snow: a dull thud and crumbs"),
    "tank_hit":              ((.5, 1.1), (60, 700), (0, .06), (.1, .8), "a full steel tank: deep, 0.5 s ring"),
    "tank_burst":            ((5, 7), (60, 1300), (.3, 2.6), (.5, 5.5), "glass, a deep boom, then a flood"),
    "car_hit":               ((.12, .5), (90, 1000), (0, .03), (.04, .3), "a thick panel: a thud with some metal"),
    "xp_small":              ((.05, .22), (700, 2400), (0, .02), (.02, .2), "a small bar or shell"),
    "race_balloon_burst":    ((.5, 1.0), (400, 2400), (0, .10), (.05, .7), "a pop, then a bucket of water"),
    "race_banana_drop":      ((.3, .8), (200, 1100), (0, .03), (.05, .5), "a hollow board: 250 to 700 Hz, a few bounces"),
    "race_wave_roll":        ((1, 1.8), (200, 1300), (.08, 1.0), (.2, 1.4), "a breaking wave"),
    "race_gull_call":        ((.8, 1.4), (900, 3000), (0, 1.0), (.03, 1.2), "a herring gull: 1 to 3 kHz"),
    "race_gull_laugh":       ((.7, 1.3), (900, 3000), (0, .6), (.03, 1.2), "a herring gull: 1 to 3 kHz"),
    "ui_hop":                ((.05, .15), (500, 2600), (0, .06), (.01, .12), "a tiny rubber squeak"),
    "ui_click":              ((.10, .28), (400, 2600), (0, .2), (.01, .2), "a rubber squeak"),
}
OFTEN = {"personal_wave", "personal_wave_big", "surfer_bonk", "surfer_slide", "surfer_wipeout", "surfer_voice_hurt",
         "surfer_voice_wipeout", "cannon_shot", "cannon_splash", "cannon_jet", "freezer_breath", "freezer_freeze",
         "freezer_shatter", "xp_small", "ui_hop", "crowd_far", "crowd_big", "cannon_beam_loop"}


def shape(x):
    """Loudness curve. The window grows with the sound (5 to 60 ms), so single drops in a splash don't count as its peak."""
    w = np.clip(len(x) / SR * .05, .005, .06)
    return np.sqrt(np.maximum(uniform_filter1d(x ** 2, secs(w), mode="constant"), 0))


def spectrum(x):
    p = np.abs(np.fft.rfft(x, max(len(x), 4800))) ** 2
    return np.fft.rfftfreq(max(len(x), 4800), 1 / SR), p


def share(x, lo, hi):
    f, p = spectrum(x)
    return p[(f >= lo) & (f < hi)].sum() / p.sum()


def measure(x):
    e = shape(x)
    k = e.argmax()
    after = np.nonzero(e[k:] < e[k] * .1)[0]
    f, p = spectrum(x)
    first = np.argmax(np.abs(x) > np.abs(x).max() * .01) / SR
    return dict(dur=len(x) / SR, peak=true_peak(x), start=first, attack=k / SR,
                decay=(after[0] if len(after) else len(x) - k) / SR, bright=(f * p).sum() / p.sum(),
                harsh=share(k_weight(x), 2500, 5500), air=share(k_weight(x), 9000, 24000), sub=share(x, 0, 45),
                dc=abs(x.mean()), flat=int((np.abs(x) > .9999).sum()), end=20 * np.log10(max(np.abs(x[-24:]).mean() * 1.4, np.std(x[-secs(.045):-secs(.025)]) * .03) / e[k] + 1e-9))


def hit_error(x, at):
    """Distance in ms from where a hit should be to the biggest jump in level near it."""
    e = np.sqrt(np.maximum(uniform_filter1d(x ** 2, secs(.006)), 0))
    lv = np.concatenate([np.zeros(secs(.02)), e])                  # 20 ms of silence in front
    k = secs(.004)
    a, b = max(secs(at - .08), 0), min(secs(at + .08), len(x) - k)
    n = np.arange(a, b) + secs(.02)
    return (a + (lv[n + k] - lv[n - k]).argmax()) / SR * 1000 - at * 1000


def seam(x):
    """How much a loop jumps where it repeats, against its usual sample to sample steps and its usual level changes."""
    m = x if x.ndim == 1 else x.mean(axis=1)
    step = np.abs(np.diff(m))
    y = np.concatenate([m[-secs(1):], m[:secs(1)]])
    lv = 20 * np.log10(np.sqrt(np.maximum(uniform_filter1d(y ** 2, secs(.05)), 0)) + 1e-6)
    hop = secs(.05)
    ch = np.abs(lv[hop:] - lv[:-hop])
    mid = len(y) // 2 - hop // 2
    return abs(m[0] - m[-1]) / (max(np.percentile(step, 99), step[:12].max(), step[-12:].max()) + 1e-9), ch[mid - hop // 2:mid + hop // 2].max(), np.percentile(ch, 99)


def alike(xs):
    """Smallest difference between any two versions, in dB over 24 bands and 12 time slices."""
    def pic(x):
        n = min(len(v) for v in xs)
        f, t, s = signal.stft(x[:n], SR, nperseg=1024, noverlap=768)
        edges = np.geomspace(80, 12000, 25)
        b = np.stack([(np.abs(s[(f >= a) & (f < c)]) ** 2).sum(axis=0) + 1e-12 for a, c in zip(edges, edges[1:])])
        b = np.stack([q.mean(axis=1) for q in np.array_split(b, 12, axis=1) if q.shape[1]], axis=1)
        return np.maximum(10 * np.log10(b / b.max()), -45)
    ps = [pic(x) for x in xs]
    return min(np.abs(a - b)[np.maximum(a, b) > -40].mean() for i, a in enumerate(ps) for b in ps[:i])


def check_effect(name):
    e = next(e for e in effects.LIST if e['name'] == name)
    bad, rows = [], []
    xs = [load(p) for p in effects.files(e)]
    for i, x in enumerate(xs):
        m = measure(x)
        m["lufs"] = integrated(x) if e["loop"] else momentary(x)
        rows.append((e["name"], i + 1, m))
        why = []
        if x.ndim != 1: why.append("not mono")
        if m["peak"] > -1.0: why.append(f"peak {m['peak']:.1f}")
        if m["flat"]: why.append("clipping")
        if m["dc"] > .002: why.append(f"dc {m['dc']:.4f}")
        if abs(m["lufs"] - e["lufs"]) > .7: why.append(f"loudness {m['lufs']:.1f}, wanted {e['lufs']}")
        if m["sub"] > .25: why.append(f"{m['sub']:.0%} below 45 Hz")
        if e["loop"]:
            j, ch, usual = seam(x)
            if j > 1.5: why.append(f"loop click {j:.1f}")
            if ch > usual * 1.3 + .5: why.append(f"loop level jump {ch:.1f} dB, usually {usual:.1f}")
        else:
            for at in e["hits"]:
                if abs(hit_error(x, at)) > 25: why.append(f"hit at {at} s is {hit_error(x, at):+.0f} ms off")
            if m["start"] > (.12 if e["hits"] else .006): why.append(f"{m['start'] * 1000:.0f} ms of silence first")
            if m["end"] > -34: why.append(f"cut off at the end ({m['end']:.0f} dB)")
        if (e["name"] in OFTEN or e["often"]) and m["harsh"] > .42: why.append(f"sharp, {m['harsh']:.0%} at 2.5 to 5.5 kHz")
        if m["air"] > .15: why.append(f"hissy, {m['air']:.0%} over 9 kHz")
        if e["name"] in REAL or e["real"]:
            for (lo, hi), key in zip((e["real"] or REAL.get(e["name"]))[:4], ("dur", "bright", "attack", "decay")):
                if not lo <= m[key] <= hi: why.append(f"{key} {m[key]:.3g}, real {lo} to {hi}")
        if why: bad.append(f"{e['name']} {i + 1}: " + "; ".join(why))
    if len(xs) > 1:
        a = alike(xs)
        rows[-1][2]["alike"] = a
        if e["name"] != "xp_small" and a < (2.0 if e["name"] in OFTEN or e["often"] else 1.5): bad.append(f"{e['name']}: two versions are nearly the same ({a:.1f} dB)")
    return rows, bad


def picture(x, ax, title):
    m = x if x.ndim == 1 else x.mean(axis=1)
    f, t, s = signal.stft(np.pad(m, (0, 512)), SR, nperseg=1024, noverlap=1024 - max(64, min(512, len(m) // 400)))
    edges = np.geomspace(45, 20000, 97)
    idx = np.clip(np.searchsorted(f, edges), 1, len(f) - 1)
    b = np.stack([(np.abs(s[a:max(c, a + 1)]) ** 2).mean(axis=0) for a, c in zip(idx, idx[1:])])
    d = 10 * np.log10(b + 1e-12)
    ax.imshow(d, origin="lower", aspect="auto", extent=(0, len(m) / SR, 0, 96), vmin=d.max() - 65, vmax=d.max(), cmap="magma")
    for h in (100, 1000, 10000):
        ax.axhline(96 * np.log(h / 45) / np.log(20000 / 45), color="w", lw=.3, alpha=.5)
    k = max(1, len(m) // 600)
    e = np.abs(m[:len(m) // k * k]).reshape(-1, k).max(axis=1)
    ax.plot(np.linspace(0, len(m) / SR, len(e)), e / e.max() * 30, color="#5fe0ff", lw=.6)
    ax.set_title(title, fontsize=7, pad=2)
    ax.tick_params(labelsize=5, length=1)
    ax.set_yticks([])


def sheets(items, name, cols=6, rows=5):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(os.path.join(ROOT, "work", "sheets"), exist_ok=True)
    for p in range(0, len(items), cols * rows):
        fig, ax = plt.subplots(rows, cols, figsize=(cols * 2.7, rows * 1.9))
        for a in ax.flat: a.axis("off")
        for a, (title, x) in zip(ax.flat, items[p:p + cols * rows]):
            a.axis("on")
            picture(x, a, title)
        fig.tight_layout(pad=.4)
        fig.savefig(os.path.join(ROOT, "work", "sheets", f"{name}{p // (cols * rows) + 1}.png"), dpi=110)
        plt.close(fig)


# ================================================================ music

STEMS = ["battle_1_groove", "battle_2_drive", "battle_3_tune", "battle_4_wild", "battle_5_boss"]
# Third-octave balance of a finished surf or rock mix against pink noise, in dB, with the room it may move.
BALANCE = [(40, 80, -4, 7), (80, 160, 2, 5), (160, 315, 1, 5), (315, 630, 0, 5), (630, 1250, -1, 5), (1250, 2500, -2, 5),
           (2500, 5000, -4, 6), (5000, 10000, -9, 7), (10000, 16000, -17, 9)]


def balance(x):
    f, p = signal.welch(x.mean(axis=1), SR, nperseg=8192)
    lv = np.array([10 * np.log10(p[(f >= a) & (f < b)].sum() + 1e-15) for a, b, _, _ in BALANCE])
    want = np.array([w for _, _, w, _ in BALANCE])
    return lv - want - np.median(lv - want)


def in_tune(x, events, beat, octaves=(0,)):
    """Share of the written notes that are really the strongest pitch class at their moment."""
    m, ok, n = x.mean(axis=1), 0, 0
    for e in events:
        a = secs(e["b"] * beat + .03)
        y = m[a:a + secs(max(.12, min(e["len"] * beat, .5)))]
        if len(y) < secs(.1): continue
        s = np.abs(np.fft.rfft(y * np.hanning(len(y)), 1 << 17))
        f = np.fft.rfftfreq(1 << 17, 1 / SR)
        def power(note):
            h = 440 * 2 ** ((note - 69) / 12)
            return sum(s[np.abs(f - h * k) < h * k * .012].max() for k in (1, 2, 3))
        ok += any(int(np.argmax([power(e["n"] + o + d) for d in range(-5, 7)])) == 5 for o in octaves)
        n += 1
    return ok / max(n, 1), n


def check_track(name):
    x = load(f"music/music_{name}.wav")
    loop = not name.endswith(("win", "lose", "ride"))
    bad = []
    pk, lu = true_peak(x), integrated(x)
    corr = np.corrcoef(x[:, 0], x[:, 1])[0, 1]
    lost = integrated(np.repeat(x.mean(axis=1)[:, None], 2, axis=1)) - lu
    side = 10 * np.log10(np.mean(x[:, 0] ** 2) / np.mean(x[:, 1] ** 2))
    if x.shape[1] != 2: bad.append("not stereo")
    if pk > -1: bad.append(f"peak {pk:.1f}")
    if lost < -3.5: bad.append(f"loses {-lost:.1f} dB in mono")
    if abs(side) > 2.5: bad.append(f"leans to one side by {side:.1f} dB")
    if loop:
        j, ch, usual = seam(x)
        m = x.mean(axis=1)
        hits = [np.abs(np.diff(m[b - 240:b + 240])).max() for b in (len(m) * q // 48 for q in range(1, 48))]                     # a kick starts as steeply on other downbeats, and that's no click
        if j > 1.5 and not (name.endswith(("_own_1_groove", "_own_2_drive")) and abs(m[0] - m[-1]) < 1.1 * np.percentile(hits, 90)): bad.append(f"loop click {j:.1f}")
        lv = [20 * np.log10(np.sqrt(np.mean(x[max(0, k):k + secs(.02)] ** 2)) + 1e-6) for q in range(1, 6) for k in (len(x) * q // 6 - secs(.03), len(x) * q // 6)]
        usual = max(usual, np.median(np.array(lv[1::2]) - np.array(lv[::2])) / 1.3)      # a section that starts with a bang does so at the loop, too
        if ch > usual * 1.3 + 1: bad.append(f"loop level jump {ch:.1f} dB, usually {usual:.1f}")
    return f"{name:18}{len(x) / SR:7.2f} s{lu:7.1f} LUFS{pk:7.1f} peak  left/right {corr:5.2f}  mono {lost:5.1f}  " + \
        " ".join(f"{b:+4.0f}" for b in balance(x)), [f"{name}: {b}" for b in bad], x


def _redwater_tune():
    import redwater
    return [{**e, "n": e["n"] + (12 if whistled else 0)} for whistled in (False, True) for e in redwater.over(
        lambda l, at, n: redwater.tune(redwater.TUNE[l][min(n % 2, len(redwater.TUNE[l]) - 1)], at=at) if (l == "B") == whistled else [])]


def _dam_tune():
    import dam
    return dam.over(dam.lead)


def _second_tune(w):
    import second
    m, seen, out = second.SET[w], {}, []
    for k, l in enumerate(m["form"].split()):
        out += second.tune(m[l][min(seen.get(l, 0) % 2, len(m[l]) - 1)], at=k * 32)       # at the pitch of the lowest voice in the tune
        seen[l] = seen.get(l, 0) + 1
    return out


MODES = ["tide", "tide_b", "tide_king", "trip", "trip_b", "trip_last"] + ["trip_" + w for w in ("coast", "redwater", "dam", "ship", "corn", "airport", "ski", "moon", "park", "city", "nap")]
PLACES = [w + b for w in ("ship", "corn", "airport", "ski", "moon") for b in ("", "_b")] + MODES


def _place_tune(w):
    import importlib
    return importlib.import_module(("trip_lands" if w in MODES[6:] else w.split("_")[0]) if w in MODES else w.removesuffix("_b")).SET[w][0]().lead()


OWN = [w + b + "_own" for w in ("battle", "redwater", "dam", "ship", "corn", "airport", "ski", "moon") for b in ("", "_b") if w + b != "moon"]


def _own_tune(w):
    import own_songs
    return (own_songs.TITLE if w == "title_own" else own_songs.BAND[w][0])().lead()


def music_report(names):
    import music
    found = sorted(f[6:-4] for f in os.listdir(os.path.join(ROOT, "music")) if f.endswith(".wav"))
    names = [n for n in found if not names or any(n.startswith(w) for w in names)]
    print(" " * 78 + "against a finished mix, in dB, 40 Hz to 16 kHz")
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", 2)), initializer=quiet) as pool:
        res = list(pool.map(check_track, names))
    bad = [b for r in res for b in r[1]]
    for r in res: print(r[0])
    x = dict(zip(names, (r[2] for r in res)))
    for STEMS_ in ([q.replace("battle", w) for q in STEMS] for w in ("battle", "battle_b", "redwater", "redwater_b", "dam", "dam_b", *PLACES, *OWN)):
        if not all(q in x for q in STEMS_):
            continue
        for k in range(1, 6):
            y = sum(x[q] for q in STEMS_[:k])
            b = balance(y)
            print(f"{STEMS_[0][:-9]} layers 1 to {k}: {integrated(y):6.1f} LUFS {true_peak(y):6.1f} peak   " + " ".join(f"{v:+4.0f}" for v in b))
            if true_peak(y) > -1: bad.append(f"layers 1 to {k} together peak at {true_peak(y):.1f}")
        for v, (lo, hi, _, room_) in zip(b, BALANCE):
            if abs(v) > room_: bad.append(f"full {STEMS_[0][:-9]} mix: {v:+.0f} dB at {lo} to {hi} Hz")
    tunes = {
        "battle_3_tune": (160, lambda: music.over_form(lambda l, at, n: music.tune(
            {"A": music.TUNE_A if n != 1 else music.TUNE_A2, "B": music.TUNE_B, "C": music.TUNE_C}[l], at=at)), .9),
        "redwater_3_tune": (160, lambda: _redwater_tune(), .9),
        "dam_3_tune": (160, lambda: _dam_tune(), .85),
        **{f"{w}_b_3_tune": (160, lambda w=w: _second_tune(w), .85) for w in ("battle", "redwater", "dam")},
        **{f"{w}_3_tune": (160, lambda w=w: _place_tune(w), .85) for w in PLACES},
        **{f"{w}_3_tune": (160, lambda w=w: _own_tune(w), .85) for w in OWN},
        "title_own": (128, lambda: _own_tune("title_own"), .75),
        "title": (128, lambda: music.tune(music.TITLE_TUNE), .75),          # other instruments play at the same time
        "race": (180, lambda: music.tune(music.RACE["A"]), .75)}
    for t, (bpm, notes, least) in tunes.items():
        if t in x:
            ok, n = in_tune(x[t], notes(), 60 / bpm, (0, -12) if "_own" in t else (0,))            # in the own songs a low instrument often has the tune
            print(f"{t}: {ok:.0%} of {n} notes measured where they are written")
            if ok < least: bad.append(f"{t}: the tune is not what was written")
    for t in ("title", "race"):
        if t in x:
            bad += [f"{t}: {v:+.0f} dB at {lo} to {hi} Hz" for v, (lo, hi, _, room_) in zip(balance(x[t]), BALANCE) if abs(v) > room_]
    print(f"\n{len(bad)} problems")
    print("\n".join(bad))
    if "sheets" in sys.argv:
        sheets([(n, x[n]) for n in names], "music", 2, 5)


def report(want):
    todo = [e for e in effects.LIST if not want or any(e["name"].startswith(w) for w in want)]
    with ProcessPoolExecutor(1 if "one" in sys.argv else 2, initializer=quiet) as pool:
        parts = list(pool.map(check_effect, [e['name'] for e in todo], chunksize=4))
    print(f"{'sound':26}{'len':>6}{'LUFS':>7}{'peak':>7}{'attack':>8}{'decay':>7}{'bright':>8}{'sharp':>7}{'alike':>7}")
    for rows, _ in parts:
        for n, i, m in (rows if want else rows[:1]):
            print(f"{n + ' ' + str(i):26}{m['dur']:6.2f}{m['lufs']:7.1f}{m['peak']:7.1f}{m['attack']:8.3f}{m['decay']:7.2f}"
                  f"{m['bright']:8.0f}{m['harsh']:7.0%}{rows[-1][2].get('alike', 0):7.1f}")
    bad = [b for _, p in parts for b in p]
    print(f"\n{len(bad)} problems")
    print("\n".join(bad))


if __name__ == "__main__":
    want = [a for a in sys.argv[1:] if a not in ("sheets", "one", "music")]
    if "music" in sys.argv:
        music_report(want)
    elif "sheets" in sys.argv:
        sheets([(e["name"], load(effects.files(e)[0])) for e in effects.LIST if not want or any(e["name"].startswith(w) for w in want)], "effects")
    else:
        report(want)
