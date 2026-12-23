"""The start of a race: countdown, GO straight into the music, the pack, a few hits and a falling bridge.
Measures how clearly each kind of sound is heard over the race music, like demo_late.py."""
import sys
import demo
import library
from core import *
from fight import Fight, BY, standing_out


def main():
    dur = 41.0
    m = Fight(dur, "race start")
    r, n = m.r, m.n
    t = tline(dur)
    count = 1.4
    go = count + 3.0

    def exact(name, version, at, family, pan=0.0):
        x = load(library.files(BY[name])[version - 1])
        m.starts.setdefault(family, []).append((at, len(x) / SR))
        m.into(family, x, at, pan)

    def rival(kind, points, family):
        """points: (second, position left to right, distance 0 to 1, pitch). The engine moves smoothly between them."""
        x = load(library.files(BY[f"{kind}_engine_loop"])[0])
        ts, pan, far, pit = (np.array(v, float) for v in zip(*points))
        a, b = secs(ts[0]), secs(ts[-1])
        q = np.arange(a, b) / SR
        k = np.cumsum(np.interp(q, ts, pit)) % len(x)
        y = np.interp(k, np.arange(len(x) + 1), np.append(x, x[0]))
        f = np.interp(q, ts, far)
        y = y * db(-24 * f)
        fade = np.clip(np.arange(b - a) / secs(.3), 0, 1) * np.clip((b - a - np.arange(b - a)) / secs(.3), 0, 1)
        g = (np.interp(q, ts, pan) * .8 + 1) * np.pi / 4
        out = m.bus.setdefault(family, np.zeros((n, 2)))
        out[a:b] += np.stack([y * np.cos(g), y * np.sin(g)], axis=1) * (fade * 2 ** .5 * .84)[:, None]
        m.starts.setdefault(family, []).extend((s, 1.0) for s in np.arange(ts[0], ts[-1] - 1, 1.0) if np.interp(s + .5, ts, far) < .3)

    exact("race_countdown", 1, count, "countdown")
    m.play("race_crowd_cheer", go + .1, -.3, .05, "crowd")

    # the grid, revving, then the pack stretches out
    rival("dart", [(0, -.6, .15, .72), (go - 1.2, -.6, .12, .78), (go, -.6, .08, 1.0), (go + 1.5, -.4, .30, 1.15), (go + 4, -.2, .75, 1.12)], "engines")
    rival("float", [(0, .5, .12, .74), (go, .5, .06, 1.0), (go + 3.0, .5, .06, 1.08), (go + 6.2, .45, .02, 1.05), (go + 7.4, .6, .30, .9), (go + 9.5, .4, .8, .9)], "engines")
    rival("tug", [(0, .1, .22, .76), (go, .1, .18, .95), (go + 3, .2, .45, 1.05), (go + 6, .2, .8, 1.0)], "engines")

    exact("dart_pass", 1, go + 2.2, "passing", -.6)
    exact("race_overtaken", 1, go + 3.1, "places")
    m.play("ram_float_light", go + 4.2, .5, 0, "ramming")
    m.play("ram_float_light", go + 5.0, .5, 0, "ramming")
    m.play("ram_float_hit", go + 6.2, .5, 0, "ramming")
    exact("race_overtake", 1, go + 7.0, "places")
    m.play("race_item_box", go + 8.3, 0, 0, "items")
    m.play("race_balloon_throw", go + 9.4, 0, 0, "items")
    m.play("race_balloon_burst", go + 10.0, -.3, .12, "items")
    rival("dart", [(go + 7.5, -.4, .6, 1.1), (go + 10, -.4, .12, .95), (go + 11.6, -.35, .02, 1.05), (go + 13.0, -.4, .02, 1.1), (go + 13.2, -.5, .1, 1.1)], "engines")
    m.play("ram_dart_light", go + 11.0, -.4, 0, "ramming")
    m.play("ram_dart_hit", go + 11.8, -.4, 0, "ramming")
    m.play("ram_dart_off", go + 13.1, -.5, 0, "ramming")
    exact("race_overtake", 2, go + 13.9, "places")
    # the shark boat comes up from behind on the right
    rival("tug", [(go + 14.0, .8, .75, 1.0), (go + 17.0, .8, .16, 1.15), (go + 18.0, .7, .02, 1.2), (go + 22.6, .5, .02, 1.1), (go + 22.9, .5, .3, .9)], "engines")
    m.play("ram_tug_light", go + 17.4, .7, 0, "ramming")
    m.play("ram_tug_hit", go + 18.4, .6, 0, "ramming")
    exact("race_overtaken", 2, go + 19.6, "places")
    m.play("ram_tug_light", go + 21.6, .5, 0, "ramming")
    m.play("ram_tug_off", go + 22.6, .5, 0, "ramming")
    exact("race_overtake", 3, go + 23.5, "places")
    exact("float_pass", 2, go + 24.4, "passing", .6)
    rival("float", [(go + 25.0, .4, .3, 1.05), (go + 28.4, .2, .35, 1.05), (go + 28.7, .2, .5, 1.0)], "engines")
    m.play("bridge_creak", go + 26.1, .1, .08, "bridge")
    m.play("bridge_fall", go + 27.7, .1, .08, "bridge")
    m.play("bridge_crash", go + 28.6, .1, .04, "bridge")
    m.play("bridge_flat", go + 28.7, .1, .04, "bridge")
    exact("race_overtake", 4, go + 30.0, "places")
    m.run()

    keys = [0, count + .2, count + .5, count + 1.2, count + 1.5, count + 2.4, go, go + 1, go + 3, go + 6, go + 9, go + 13, go + 18, go + 18.6, go + 21, go + 25, go + 30, dur]
    rp = np.interp(t, keys, [.08, .10, .5, .12, .55, .3, .8, .7, .95, .7, .9, .75, .85, .55, .9, .75, .95, .85])
    boost, thump = np.zeros(n), np.zeros(n)
    for a, l in ((go + .6, 1.5), (go + 20.6, 1.9)):
        boost[secs(a):secs(a + l)] = 1
    car = demo._engine(rp + .1 * boost, np.clip(rp * 1.1 - .1, 0, 1), boost, ((np.sin(t * 1.1) > .86) & (t > go)) * .6, np.where(t > go, rp, 0) * .45, np.zeros(n), thump, SR)
    m.bus["your car"] = np.stack([car, car], axis=1) * db(demo.ENGINE_DB)

    crowd = demo.looped("effects/race_crowd_loop.wav", n) * np.interp(t, [0, go, go + 1.5, go + 5], [1, 1, .5, 0])
    m.bus["crowd loop"] = np.stack([crowd, np.roll(crowd, 700)], axis=1)
    a = secs(go)
    music = np.zeros((n, 2))
    music[a:] = demo.looped("music/music_race.wav", n - a)
    crash = go + 28.6
    music *= np.interp(t, [crash - .05, crash + .05, crash + 1, crash + 1.6], [1, db(-3), db(-3), 1])[:, None]
    m.bus["music"] = music

    mix = sum(m.bus.values())
    race = slice(secs(go + 2), secs(dur - 3))
    print(f"{m.played} effects played, {m.skipped} skipped, {integrated(mix[race]):.1f} LUFS before the limiter, peak {true_peak(mix):+.1f}")
    fams = [k for k in m.bus if k in m.starts]
    s = standing_out(m, fams)
    for k, v in sorted(m.bus.items(), key=lambda q: -integrated(q[1][race])): print(f"  {k:12}{integrated(v[race]):6.1f} LUFS on average, loudest moment {momentary(v[race]):6.1f}")
    print(f"{'':13}{'typical':>9}{'weak 20%':>10}{'heard':>8}")
    for k in sorted(fams, key=lambda k: -np.median(s[k])):
        print(f"{k:13}{np.median(s[k]):9.1f}{np.percentile(s[k], 20):10.1f}{np.mean(s[k] > 0):8.0%}")
    e = np.abs(lp(mix.mean(axis=1), 3000))
    w = e[secs(go - .05):secs(go + .05)]
    print(f"the countdown and the music hit together: loudest rise {(np.argmax(np.diff(uniform_filter1d(w, 48))) / SR - .05) * 1000:+.0f} ms from GO")
    out = limit(mix * db(-15 - integrated(mix)), -1.2)
    out[-secs(2.5):] *= (np.cos(np.linspace(0, np.pi / 2, secs(2.5))) ** 2)[:, None]
    print(f"demo {len(out) / SR:.0f} s, {integrated(out):.1f} LUFS, peak {true_peak(out):.1f}")
    if "save" in sys.argv:
        save("demo/demo_race_start.wav", out)


if __name__ == "__main__":
    quiet()
    main()
