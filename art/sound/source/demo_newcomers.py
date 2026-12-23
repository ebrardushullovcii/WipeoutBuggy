"""A late wave on the giant dam with everything that came last: the new enemies, Big Phony's bag, Grandpa, a merged tower, a car trick, new evolutions, and Nana at the wheel.
It obeys the README, and measures how clearly each of them stands out."""
import sys
import demo
import fight
from core import *
from fight import Fight, WEAPONS, standing_out, _groups

BAR = 1.5
SIX = ("gulp", "nest egg", "wall of sound", "bubble wrap", "personal wave", "shark pack")


def build():
    dur = 62.0
    m = Fight(dur, "newcomers")
    n, r = m.n, m.r
    go, end = 4.0, 57.0
    P = lambda fam, name, at, pan=0.0, far=.06: m.play(name, go + at, pan, far, fam)
    L = lambda fam, name, a, b, pan=0.0, far=.06: m.loop(name, go + a, go + b, pan, far, fam)
    for k, w in enumerate(SIX):                                    # one after the other joins in
        q = len(m.queue)
        WEAPONS[w](m, 48)
        m.queue[q:] = [(at + go, *rest) for at, *rest in m.queue[q:] if at > 3 + 5 * k]
    for w in SIX: m.bus.pop(w, None)                               # loops that started too early
    P("the driver", "nana_nitro_start", -3.2, 0, 0); P("the driver", "nana_nitro_boost", 6.2, 0, 0); P("the driver", "nana_nitro_jump", 29.0, 0, 0); P("the driver", "nana_nitro_ouch", 40.5, 0, 0); P("the driver", "nana_nitro_win", 54.6, 0, 0)
    for s in np.arange(3, 12, .55): P("rubber surfer", "rubber_boing", s, r.uniform(-.5, .5), .1)
    P("rubber surfer", "rubber_pop", 8.0, .3); P("rubber surfer", "rubber_deflate", 11.8, .3)
    L("the leader", "leader_loop", 9, 15.6, -.5, .15); P("the leader", "leader_command", 12.5, -.5); P("the leader", "leader_beaten", 15.6, -.4); P("the leader", "leader_chest", 15.77, -.4)
    P("the chain", "chain_link", 18.5); L("the chain", "chain_cancan_loop", 19.5, 25.4, 0, .04); P("the chain", "chain_weak", 21, .7); P("the chain", "chain_close", 23.4); P("the chain", "chain_weak", 24.2, .7); P("the chain", "chain_torn", 25.4, .3)
    for s in np.arange(26, 36, .5): P("tough ones", "tough_hit_pot" if r.random() < .5 else "tough_hit", s, r.uniform(-.6, .6), .1)
    P("tough ones", "tough_off", 33.0, .3)
    P("Big Phony's bag", "decoy_bag_throw", 14.0, .6, .12); P("Big Phony's bag", "bag_flies", 15.4, .5, .12); P("Big Phony's bag", "bag_lands", 17.0, .4, .12); L("Big Phony's bag", "bag_fight_loop", 18.0, 26.0, .5, .15); P("Big Phony's bag", "bag_bursts", 26.0, .5, .12); P("Big Phony's bag", "bag_teeth_out", 26.8, .5, .1); L("Big Phony's bag", "bag_teeth_loop", 27.2, 30.2, .5, .1)
    P("Grandpa", "board_fling", 30.0, 0, 0); L("Grandpa", "grandpa_sleeps_loop", 30.1, 31.4, -.2, .05); P("Grandpa", "grandpa_lands", 31.4, -.2); P("Grandpa", "grandpa_wakes", 32.4, -.2); P("Grandpa", "grandpa_shouts", 33.2, -.2); L("Grandpa", "grandpa_stomps_loop", 36, 39, -.4, .08)
    P("merged tower", "frankenfridge_attack", 36.6, .5, .1); P("merged tower", "frankenfridge_hug", 40.2, .4); P("merged tower", "frankenfridge_hug", 41.4, .2)
    P("car trick", "flop_falls", 42.6, 0, 0); P("car trick", "flop_lands", 43.4, 0, 0); P("car trick", "flop_judges", 43.65, 0, .02)
    m.play("wave_start", go - 2.05, family="signals"); m.play("wave_clear", end - .6, family="signals")
    for s in np.sort(r.uniform(go + 1, end - 2, 330)):
        p, f = r.uniform(-.8, .8), r.uniform(.1, .4)
        m.play("surfer_bonk", s, p, f, "hits")
        if r.random() < .4: m.play("surfer_wipeout", s + .1, p, f, "hits")
        if r.random() < .1: m.play("surfer_voice_wipeout", s + .1, p, f, "voices")
        if r.random() < .25: m.play("xp_small", s + .6, 0, .05, "xp")
    m.run()
    u = np.arange(n) / SR
    keys = np.arange(go, end, 2.6)
    rp = np.interp(u, np.concatenate([[0, go], keys + .5, [end, end + 3, dur]]), np.concatenate([[.05, .2], .5 + .35 * r.random(len(keys)), [.5, .1, .05]]))
    z = np.zeros(n)
    car = demo._engine(rp, np.clip(rp * 1.1 - .1, 0, 1), z, z, rp * .4, z, z, SR) * db(demo.ENGINE_DB)
    m.bus["engine"] = np.stack([car, car], axis=1)
    lake = demo.looped("effects/dam_loop.wav", n)
    crowd = demo.looped("effects/crowd_big.wav", n) * np.interp(u, [go, go + 5, end - 1, end], [0, .9, .9, 0])
    m.bus["crowd"] = np.stack([lake, np.roll(lake, secs(23))], axis=1) + crowd[:, None]
    a = secs(go)
    y = np.zeros((n, 2))
    for name, on in (("1_groove", 0), ("2_drive", 0), ("3_tune", 4), ("4_wild", 16)):
        y[a:] += demo.looped(f"music/music_dam_{name}.wav", n - a) * (np.clip((u[a:] - go - on * BAR) / .05 + (on == 0), 0, 1) * np.clip((end - .6 - u[a:]) / .06, 0, 1))[:, None]
    duck = np.ones(n)
    for at, depth, l in ((go + 33.9, -6, 1.0), (go + 43.4, -4, .6)): duck = np.minimum(duck, np.interp(u, [at - .05, at + .05, at + l, at + l + .5], [1, db(depth), db(depth), 1]))
    m.bus["music"] = y * duck[:, None]
    return m


def main():
    m = build()
    mix = sum(m.bus.values())
    print(f"{m.played} effects played, {m.skipped} skipped by the limits, {m.most} at once at most")
    fams = [k for k in m.bus if k in m.starts]
    for k, v in sorted(standing_out(m, fams).items(), key=lambda q: -np.median(q[1])): print(f"{k:18}{np.median(v):6.1f} dB typical, weak 20% {np.percentile(v, 20):6.1f}, heard {np.mean(v > 0):4.0%}")
    out = limit(mix * db(-15 - integrated(mix)), -1.2)
    out[-secs(1.5):] *= np.linspace(1, 0, secs(1.5))[:, None]
    print(f"whole mix {integrated(mix):.1f} LUFS. demo {len(out) / SR:.0f} s, {integrated(out):.1f} LUFS, peak {true_peak(out):.1f}")
    if "save" in sys.argv: save("demo/demo_newcomers.wav", out)


if __name__ == "__main__":
    quiet()
    main()
