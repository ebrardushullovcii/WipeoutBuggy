"""A late wave: six weapons, four towers and Tiny the board giant. The real test of whether everything still has room.

It obeys the README: limits, gaps, random versions, 24 voices in total and the ducking notes. Every family of sounds is on its
own track, so the script can also measure how clearly each one stands out."""
import sys
import demo
from core import *
from fight import (Fight, WEAPONS, standing_out, _groups)

BAR = 1.5
SIX = ("personal wave", "whale", "beach ball", "duck army", "shark pack", "bubble blower")


def late_wave(trouble=False):
    """Builds the whole wave. trouble: tower breakers knock out the lightning tower far away, and more of the second set. Returns the mixer with every family on its own track, and the fight as a slice."""
    dur = 68.0
    m = Fight(dur, "late wave")
    r, n = m.r, m.n
    t = tline(dur)
    sign = .5
    go = sign + 2.04
    boss = go + 8 * BAR                                            # Tiny arrives
    down = go + 33 * BAR                                           # and slips
    end = go + 37 * BAR                                            # all clear
    heat = np.interp(t, [0, go, go + 5, boss, boss + 4, down, end, end + .5], [.1, .3, .7, .8, .75, 1, .6, 0])

    # ---- the six weapons at their real rates
    for w in SIX:
        k = len(m.queue)
        WEAPONS[w](m, end - go - 1)
        m.queue[k:] = [(at + go, *rest) for at, *rest in m.queue[k:] if at + go < end - .5]
    march = m.bus.pop("duck army", None)                           # the loop was written without the offset
    if march is not None:
        late = np.zeros((n, 2))
        late[secs(go):] = march[:n - secs(go)]
        m.bus["duck army"] = late * (t < end)[:, None]

    def beaten(at, count, pan, far, small=0.0):
        for _ in range(count):
            d = at + r.uniform(0, .35)
            p, f = np.clip(pan + r.uniform(-.25, .25), -1, 1), np.clip(far + r.uniform(-.1, .1), 0, .9)
            tiny = r.random() < small
            m.play("surfer_bonk", d, p, f, "hits")
            if r.random() < .5:
                m.play("small_wipeout" if tiny else "surfer_wipeout", d + r.uniform(.05, .3), p, f, "hits")
                if r.random() < .22: m.play("small_voice_wipeout" if tiny else "surfer_voice_wipeout", d + .04, p, f, "voices")
                if r.random() < .4: m.play("xp_small", d + r.uniform(.5, 1.6), 0, .05, "xp")
            elif r.random() < .15:
                m.play("small_voice_hurt" if tiny else "surfer_voice_hurt", d + .02, p, f, "voices")

    for s in np.arange(go + .5, end - 1, .55):
        beaten(s, r.poisson(2.6 * heat[secs(s)]), r.uniform(-.7, .7), r.uniform(.08, .3), .25 if s > go + 28 else 0)

    # ---- four towers
    for s in _groups(m, 2.2, end - go - 1, 1.2):
        m.play("cannon_wave", go + s, -.7, .25, "water cannon")
    for s in _groups(m, 2.0, end - go - 1, .6):
        m.play("freezer_breath", go + s, .7, .28, "freezer")
        if r.random() < .5: m.play("freezer_freeze", go + s + .45, .6, .3, "freezer")
        if r.random() < .5: m.play("freezer_shatter", go + s + 1.5, .6, .3, "freezer")
    for s in _groups(m, 2.0, end - go - 1, 1.6):
        m.play("fan_gust", go + s, -.35, .22, "giant fan")
    for s in (go + 6, go + 24.6, go + 43.4):
        m.play("fan_lift", s, -.35, .2, "giant fan")
    for s in _groups(m, 1.6, end - go - 1, .9):
        m.play("bolt_zap", go + s, .4, .2, "lightning tower")
        for k in range(3): m.play("bolt_jump", go + s + .07 * (k + 1), .4 + .1 * k, .22, "lightning tower", 1.06 ** k)
    bang = go + 21 * BAR - 1.1
    m.play("bolt_big_bang", bang, .3, .05, "big bang")
    beaten(bang + 1.3, 24, 0, .15)

    # ---- enemies with their own entrances
    for k in range(5):                                             # the goose comes up from behind on the right, then bites
        m.play("goose_honk", go + 4.2 + 1.05 * k, .95 - .1 * k, .50 - .10 * k, "goose")
    m.loop("goose_run_loop", go + 6.0, go + 9.4, .7, .12, "goose")
    m.play("goose_bite", go + 9.1, .4, .03, "goose")
    m.play("car_hit", go + 9.4, 0, 0, "car hit")
    m.play("goose_wipeout", go + 10.6, .3, .06, "goose")
    for s, p in ((go + 3, -.5), (go + 26.3, .5), (go + 40.2, -.3)):
        m.loop("kite_fly_loop", s - 2.5, s, p, .15, "kite surfers")
        m.play("kite_voice", s - 1.9, p, .15, "kite surfers")
        m.play("kite_fall", s, p, .12, "kite surfers")
        m.play("kite_crash", s + 1.55, p, .12, "kite surfers")
    for s, p in ((go + 27.5, -.4), (go + 37.5, .4)):
        m.play("carrier_burst", s, p, .1, "crowd carrier")
        for k in range(3): m.play("small_voice_cheer", s + 1.8 + .6 * k, p, .15, "voices")
    m.loop("small_run_loop", go + 29, end - 1, 0, .05, "voices")

    # ---- Tiny
    m.play("tiny_entrance", boss, .1, .08, "Tiny")
    walk = [boss + 3.4 + .8 * k for k in range(60)]
    smash = (boss + 13.0, boss + 26.2)
    stun = (smash[1] + 3.2, smash[1] + 7.2)
    for s in walk:
        if s < down - .3 and not any(a - .2 < s < a + 3.2 for a in smash) and not stun[0] - .2 < s < stun[1]:
            m.play("tiny_step", s, .1, .12, "Tiny")
    for s in smash:
        m.play("tiny_smash", s, .1, .05, "Tiny")
        m.play("car_hit", s + 1.62, 0, 0, "car hit")
    m.loop("tiny_stunned_loop", *stun, .1, .08, "Tiny")
    for s in np.arange(boss + 4, down - .5, .62):
        weak = stun[0] < s < stun[1]
        m.play("tiny_hit" if weak else "tiny_block", s + r.uniform(0, .2), .1, .12, "Tiny")
        if weak and r.random() < .5 or r.random() < .06: m.play("tiny_hurt", s + .1, .1, .08, "Tiny")
    m.play("tiny_wipeout", down, .1, .03, "Tiny")
    for s in (boss + 8.1, boss + 21, boss + 33): m.play("tank_hit", s, .3, .3, "tank")
    m.play("tank_crack", boss + 33.2, .3, .15, "tank")

    if trouble:                                                    # far off on the right, while Tiny keeps you busy
        a = go + 16.2
        m.play("breaker_growl", a - 1.6, .8, .45, "tower breakers")
        for k in range(9): m.play("breaker_step", a - 3 + .333 * k, .8, .5, "tower breakers")
        for k in range(4): m.play("breaker_smash", a + 1.8 * k, .8, .5, "tower breakers")
        for k in (0, 1): m.play("tower_alarm", a + .8 + 5.4 * k, .8, 0, "tower alarm")
        m.play("tower_knocked", a + 8.0, .8, 0, "tower knocked out")
        m.queue = [q for q in m.queue if not (q[4] == "lightning tower" and a + 8 < q[0] < go + 36.6)]
        m.loop("tower_down_loop", go + 31, go + 33.4, .3, .1, "tower repair")
        m.play("tower_repair_park", go + 33.4, 0, 0, "tower repair")
        m.play("tower_repair_done", go + 36.4, 0, 0, "tower repair")
        for s in (go + 28.4, go + 41.8):                           # two breakers near you
            for k in range(7): m.play("breaker_step", s + .333 * k, -.4, .15, "tower breakers")
            for k in range(3): m.play("breaker_hit", s + .7 * k, -.4, .15, "tower breakers")
            m.play("breaker_wipeout", s + 2.2, -.4, .12, "tower breakers")
        m.play("chest_appear", go + 29.8, -.7, 0, "chest")
        m.loop("chest_hurry_loop", go + 42.6, go + 45.4, -.5, .15, "chest", 1.3, .05)
        m.play("chest_gone", go + 45.5, -.5, .15, "chest")
        for s in (go + 11.2, go + 31.6): m.play("boost_full", s, 0, 0, "boost full")

    m.play("wave_start", sign, family="signals")
    m.play("wave_clear", end, family="signals")
    for s in (go + 14, go + 33, down + 2.6, down + 3.1, end + 1.9): m.play("xp_large", s, 0, .05, "xp")
    for s in np.arange(down + 2.2, end + 1.4, .16): m.play("xp_small", s, 0, .05, "xp")
    m.run()

    # ---- car, crowd, music
    keys = np.arange(go, end, 2.6)
    rp = np.interp(t, np.concatenate([[0, go], keys + .5, [end + .2, end + 3, dur]]), np.concatenate([[.05, .2], .55 + .35 * r.random(len(keys)), [.6, .2, .05]]))
    boost, thump = np.zeros(n), np.zeros(n)
    for a in (go + 5.5, go + 25.6, go + 39):
        boost[secs(a):secs(a + 1.7)] = 1
        thump[secs(a + 2.0)] = .6
    car = demo._engine(rp + .1 * boost, np.clip(rp * 1.1 - .1, 0, 1), boost, ((np.sin(t * .9) > .85) & (t > go) & (t < end)) * .6, rp * .45, np.zeros(n), thump, SR)
    m.bus["engine"] = np.stack([car, car], axis=1) * db(demo.ENGINE_DB)
    beach = demo.looped("effects/beach_loop.wav", n)
    m.bus["crowd"] = np.stack([beach, np.roll(beach, secs(23))], axis=1) + \
        (demo.looped("effects/crowd_far.wav", n) * np.clip(heat * 3, 0, 1) + demo.looped("effects/crowd_big.wav", n) * np.clip(heat * 1.5 - .4, 0, 1))[:, None]

    a = secs(go)
    tt = np.arange(n - a) / SR
    after = np.ceil((boss + 3.4 - go) / BAR) * BAR                 # the bar after the entrance
    off = down + 1.6 - go
    music = np.zeros((n, 2))
    boss_layer = np.zeros((n, 2))
    for name, on, stop in (("1_groove", 0, 99), ("2_drive", 0, 99), ("3_tune", 4 * BAR, 99), ("4_wild", 21 * BAR, 99), ("5_boss", after, off)):
        x = demo.looped(f"music/music_battle_{name}.wav", n - a)
        g = np.clip((tt - on) / .05 + (on == 0), 0, 1) * np.clip((end - go - tt) / .06, 0, 1) * np.clip((stop + 3 - tt) / 3, 0, 1)
        (boss_layer if name == "5_boss" else music)[a:] += x * g[:, None]
    duck = np.ones(n)
    for at, depth, l in ((bang + 1.0, -6, 3), (boss + .5, -4, 2.2), (down + 1.4, -4, 2.5)):
        duck = np.minimum(duck, np.interp(t, [at - .1, at + .1, at + l, at + l + .8], [1, db(depth), db(depth), 1]))
    for s, name, *_ in m.queue:
        if name == "whale_flop":
            duck = np.minimum(duck, np.interp(t, [s, s + .05, s + .7, s + 1.1], [1, db(-2), db(-2), 1]))
    m.bus["music"], m.bus["boss music"] = music * duck[:, None], boss_layer * duck[:, None]

    m.starts["boss music"] = [(q, 1.0) for q in np.arange(boss + 6, down - 3, 1.0)]
    return m, slice(secs(boss + 4), secs(down))


def main():
    trouble = "trouble" in sys.argv
    m, fight = late_wave(trouble)
    mix = sum(m.bus.values())
    print(f"{m.played} effects played, {m.skipped} skipped by the limits, {m.most} at once at most")
    raw = integrated(mix[fight])
    print(f"whole fight {raw:.1f} LUFS before the limiter, peak {true_peak(mix):+.1f}")
    fams = [k for k in m.bus if k in m.starts]
    s = standing_out(m, fams)
    print(f"{'':17}{'LUFS':>7}{'typical':>9}{'weak 20%':>10}{'heard':>8}")
    for k in sorted(fams, key=lambda k: -np.median(s[k])):
        print(f"{k:17}{integrated(m.bus[k][fight]):7.1f}{np.median(s[k]):9.1f}{np.percentile(s[k], 20):10.1f}{np.mean(s[k] > 0):8.0%}")
    for k in ("music", "engine", "crowd"):
        print(f"{k:17}{integrated(m.bus[k][fight]):7.1f}")
    out = limit(mix * db(-15 - integrated(mix)), -1.2)
    out[-secs(1.5):] *= (np.cos(np.linspace(0, np.pi / 2, secs(1.5))) ** 2)[:, None]
    crest = true_peak(out) - integrated(out)
    f, p = signal.welch(out.mean(axis=1), SR, nperseg=8192)
    print(f"demo {len(out) / SR:.0f} s, {integrated(out):.1f} LUFS, peak {true_peak(out):.1f}, peaks {crest:.0f} dB over the loudness")
    if "save" in sys.argv:
        save("demo/demo_late_wave_2.wav" if trouble else "demo/demo_late_wave.wav", out)


if __name__ == "__main__":
    quiet()
    main()
