"""A one minute wave the way the game should sound. It obeys the README table: random versions, random pitch,
how many at once and the shortest gap. The engine is a copy of the game's EngineSound.cpp."""
import sys
from numba import njit
import effects
from core import *

BY = {e["name"]: e for e in effects.LIST}
BAR = 1.5
ENGINE_DB = -8            # EngineSound.cpp is as loud as the whole music without this


@njit(cache=True)
def _engine(rpm, load, boost, skid, wind, spl, thump, sr):
    out = np.zeros(len(rpm))
    sr_, sl, sb, ss, sw, sp = .2, 0., 0., 0., 0., 0.
    ph = whine = tph = tenv = a = b = c = d = e = 0.0
    seed = 12345
    s = 1 - np.exp(-14 / sr)
    for i in range(len(rpm)):
        if thump[i] > 0:
            tenv, tph = max(tenv, thump[i]), 0.0
        sr_ += (rpm[i] - sr_) * s; sl += (load[i] - sl) * s; sb += (boost[i] - sb) * s
        ss += (skid[i] - ss) * s; sw += (wind[i] - sw) * s; sp += (spl[i] - sp) * s
        ph = (ph + (34 + sr_ * 92 + sb * 16) / sr) % 2
        p = ph * 2 * np.pi
        x = np.sin(p) * .55 + np.sin(p * 2 + .4) * .34 + np.sin(p * .5) * .3 + np.sin(p * 3) * (.08 + .2 * sl)
        x = np.tanh(x * (1.2 + 1.8 * sl))
        a += (x - a) * min((420 + 1500 * sl + 700 * sr_) * 6.28 / sr, .9)
        m = a * (.11 + .10 * sl)
        seed = (seed * 1664525 + 1013904223) & 0xffffffff
        n = (seed - (1 << 32) if seed >= (1 << 31) else seed) / 2147483648
        b += (n - b) * .24; c += (n - c) * .05; d += (n - d) * .42; e += (n - e) * .12
        whine = (whine + (260 + 540 * sb + 120 * sr_) / sr) % 1
        m += sb * (b * .34 + np.sin(whine * 2 * np.pi) * .035) + sw * c * .55 + ss * (d - b) * .26 + sp * e * .5
        if tenv > .0005:
            tph += (46 + 60 * tenv) / sr
            m += (np.sin(tph * 2 * np.pi) * .55 + b * .35) * tenv
            tenv *= np.exp(-11 / sr)
        out[i] = np.tanh(m * 1.15)
    return out


class Mixer:
    def __init__(self, dur):
        self.n = secs(dur)
        self.out = np.zeros((self.n, 2))
        self.r = rng("demo")
        self.queue, self.skipped, self.played = [], 0, 0
        self.cache = {}

    def play(self, name, at, pan=0.0, far=0.0):
        """far: 0 is next to the camera, 1 is across the map."""
        self.queue.append((at, name, pan, far))

    def run(self):
        busy, last, pick = {}, {}, {}
        for at, name, pan, far in sorted(self.queue):
            e = BY[name]
            now = [t for t in busy.get(name, []) if t > at]
            if len(now) >= e["voices"] or at - last.get(name, -9) < e["gap"] / 1000:
                self.skipped += 1
                continue
            fs = effects.files(e)
            v = self.r.integers(len(fs))
            if len(fs) > 1 and v == pick.get(name):
                v = (v + 1) % len(fs)
            pick[name], last[name] = v, at
            x = self.cache.setdefault(fs[v], load(fs[v]))
            sp = 1 + self.r.uniform(-1, 1) * e["pitch"] / 100
            x = np.interp(np.arange(0, len(x) - 1, sp), np.arange(len(x)), x)
            if far:
                x = lp(x, 16000 * (1 - far) ** 1.5 + 1500, 1) * db(-15 * far)
            busy[name] = now + [at + len(x) / SR]
            self.put(x, at, pan)
            self.played += 1

    def put(self, x, at, pan=0.0):
        a = (pan * .8 + 1) * np.pi / 4
        add(self.out, np.stack([x * np.cos(a), x * np.sin(a)], axis=1) * 2 ** .5 * .84, at)


def looped(path, n):
    x = load(path)
    return np.resize(x, (n,) + x.shape[1:]) if x.ndim == 1 else np.tile(x, (n // len(x) + 1, 1))[:n]


def main():
    dur = 64.0
    m = Mixer(dur)
    r = m.r
    n = m.n
    t = tline(dur)
    sign = 1.2                                  # the sign drops
    go = sign + 2.05                            # its last chord is the first beat of the battle music
    end = go + 36 * BAR                         # wave clear, exactly on a bar
    heat = np.interp(t, [0, go, go + 12, go + 24, go + 36, end - 2, end], [0, .08, .3, .55, .95, 1, 0])
    at_heat = lambda s: heat[min(secs(s), n - 1)]

    m.play("wave_start", sign)
    m.play("wave_clear", end)
    for s in (go - .3, go + .5, go + 1.6):
        m.play("surfer_voice_cheer", s, r.uniform(-.6, .6), .45)

    def beaten(at, count, pan, far):
        """A weapon hits a group."""
        for _ in range(count):
            d = at + r.uniform(0, .35)
            p, f = np.clip(pan + r.uniform(-.25, .25), -1, 1), np.clip(far + r.uniform(-.1, .1), 0, .9)
            m.play("surfer_bonk", d, p, f)
            if r.random() < .55:
                m.play("surfer_wipeout", d + r.uniform(.05, .3), p, f)
                if r.random() < .28: m.play("surfer_voice_wipeout", d + .04, p, f)
                if r.random() < .5: m.play("xp_small", d + r.uniform(.5, 1.6), 0, .05)
            elif r.random() < .18:
                m.play("surfer_voice_hurt", d + .02, p, f)

    s = go + 2.0
    while s < end - .6:                         # the buggy's own wave, never stops
        h = at_heat(s)
        m.play("personal_wave" if h < .5 else "personal_wave_big", s, 0, .04)
        beaten(s + .25, r.poisson(1 + 5 * h), r.uniform(-.4, .4), .12)
        s += 1.8 - .4 * h
    s = go + 3.1
    while s < end - .8:                         # a water cannon to the left
        h = at_heat(s)
        if h < .55:
            m.play("cannon_shot", s, -.55, .25)
            m.play("cannon_splash", s + .55, -.3, .3)
            beaten(s + .6, r.poisson(1 + 4 * h), -.35, .3)
        else:
            m.play("cannon_wave", s, -.5, .25)
            beaten(s + .7, r.poisson(4), -.3, .3)
        s += 1.5 if h < .55 else 2.2
    s = go + 10
    while s < end - 1:                          # a freezer to the right
        m.play("freezer_breath", s, .6, .25)
        if r.random() < .6:
            m.play("freezer_freeze", s + .45, .5, .3)
            if r.random() < .3: m.play("surfer_voice_cold", s + .6, .5, .3)
            if r.random() < .5: m.play("freezer_shatter", s + 1.7, .5, .3)
        s += 1.9
    for s in (go + 25, go + 28.4, go + 31.5):   # a second cannon with the cutting jet
        m.play("cannon_jet", s, .2, .4)
        beaten(s + .1, 3, .2, .4)
    m.play("freezer_snowball_throw", go + 33.2, .6, .2)
    m.play("freezer_snowball_hit", go + 35.4, .1, .15)
    beaten(go + 35.4, 7, .1, .15)
    for s in (go + 20, go + 26.5, go + 29.2, go + 33, go + 38.4):
        m.play("car_hit", s)
    for s in (go + 27, go + 29, go + 30.8, go + 34, go + 36.2, go + 37.7, go + 40):
        m.play("tank_hit", s, .3, .3)
    m.play("tank_crack", go + 31, .3, .2)
    m.play("road_open", go + 17.9, -.5, .15)
    m.play("tank_crack", go + 38.2, .3, .15)
    flood = go + 45 - 1.2
    m.play("cannon_flood", flood, -.2, .05)
    beaten(flood + 1.5, 26, -.2, .15)
    beaten(flood + 2.3, 22, 0, .2)
    for s in (go + 13, go + 30, end + 1.9, end + 2.5):
        m.play("xp_large", s, 0, .05)
    for s in np.arange(end - 2.5, end + 1.6, .16):
        m.play("xp_small", s, 0, .05)
    m.run()
    fx = m.out

    # The car, as the game makes it.
    keys = [0, 2, go, go + 1, go + 4, go + 7, go + 9, go + 12, go + 15, go + 20, go + 23, go + 28, go + 30, go + 37, go + 42, go + 47, end, end + 3, dur]
    rp = np.interp(t, keys, [.05, .05, .2, .5, .8, .55, .9, .6, .75, .5, .9, .6, .85, .55, .9, .6, .7, .2, .05])
    boost = np.zeros(n)
    for a, b in ((go + 7.5, 1.6), (go + 21, 1.8), (go + 40, 2.2)):
        boost[secs(a):secs(a + b)] = 1
    skid = ((np.sin(t * .9) > .82) & (t > go) & (t < end)) * .6
    thump = np.zeros(n)
    for a in (go + 10.2, go + 23.9, go + 43.1):
        thump[secs(a)] = .6
    car = _engine(rp + .1 * boost, np.clip(rp * 1.1 - .1, 0, 1), boost, skid, rp * .45, np.zeros(n), thump, SR)
    car = np.stack([car, car], axis=1) * db(ENGINE_DB)

    # Background and crowds.
    beach = looped("effects/beach_loop.wav", n)
    back = np.stack([beach, np.roll(beach, secs(23))], axis=1)
    far, big = looped("effects/crowd_far.wav", n), looped("effects/crowd_big.wav", n)
    back += (far * np.clip(heat * 4, 0, 1))[:, None] + (big * np.clip(heat * 1.7 - .6, 0, 1))[:, None]
    ring = np.interp(t, [go + 39.2, go + 39.3, go + 43.6, go + 44], [0, 1, 1, 0])
    back += (np.roll(looped("effects/tank_alarm_loop.wav", n), secs(go + 39.2)) * ring)[:, None] * [.6, .9]

    # Four layers that open on bar lines.
    music = np.zeros((n, 2))
    a = secs(go)
    names = ("1_groove", "2_drive", "3_tune", "4_wild")
    for k, (name, bar) in enumerate(zip(names, (0, 6, 14, 24))):
        x = looped(f"music/music_battle_{name}.wav", n - a)
        tt = np.arange(n - a) / SR
        g = np.clip((tt - bar * BAR) / .05 + (1 if bar == 0 else 0), 0, 1) * np.clip((36 * BAR - tt) / .06, 0, 1)
        music[a:] += x * g[:, None]
    duck = np.interp(t, [flood + .8, flood + 1.1, flood + 3.4, flood + 4.2], [1, db(-4), db(-4), 1])
    music *= duck[:, None]

    mix = fx + car + back + music
    i = slice(secs(go + 12), secs(end))
    print(f"{m.played} effects played, {m.skipped} skipped by the limits")
    for name, x in (("effects", fx), ("car", car), ("background", back), ("music", music), ("everything", mix)):
        print(f"{name:12}{integrated(x[i]):7.1f} LUFS in the fight, peak {true_peak(x):5.1f}")
    mix = limit(mix * db(-16 - integrated(mix)), -1.2)
    mix[-secs(1.5):] *= (np.cos(np.linspace(0, np.pi / 2, secs(1.5))) ** 2)[:, None]
    print(f"demo {len(mix) / SR:.0f} s, {integrated(mix):.1f} LUFS, peak {true_peak(mix):.1f}")
    save("demo/demo_wave.wav", mix)


def audible():
    """Does a sound stand out of the full fight? Compares its loudest moment with the mix around it, band by band."""
    x = load("demo/demo_wave.wav").mean(axis=1)[secs(35):secs(53)]
    edges = np.geomspace(60, 12000, 23)

    def bands(y):
        f, _, s = signal.stft(y, SR, nperseg=2048, noverlap=1024)
        return np.stack([(np.abs(s[(f >= a) & (f < b)]) ** 2).sum(axis=0) + 1e-14 for a, b in zip(edges, edges[1:])])
    around = np.median(bands(x), axis=1)
    rows = []
    for e in effects.LIST:
        if e["group"] in ("Menus", "Background") or e["loop"]:
            continue
        b = bands(np.pad(load(effects.files(e)[0]) * .84, 2048)) * db(-2) ** 2
        over = 10 * np.log10(b.max(axis=1) / around)
        rows.append((np.sort(over)[-3:].mean(), e["name"], e["prio"]))
    print("dB over the fight in the three clearest bands, next to the camera:")
    print("  ".join(f"{n} {v:+.0f}{'*' if p == 'high' else ''}" for v, n, p in sorted(rows)))


if __name__ == "__main__":
    quiet()
    audible() if "audible" in sys.argv else main()
