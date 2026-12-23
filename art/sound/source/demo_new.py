"""One minute with the best of the new sounds: a round starts, five new towers, the last weapons, the Golden Duck, and King Kelvin.

It obeys the README: limits, gaps, random versions, 24 voices and the ducking notes."""
import sys
import demo
from core import *
from fight import Fight, standing_out

BAR = 1.5
FIGHT = 3.3 + 4 * BAR                                              # the battle music starts here, on the bar


def bar(k):
    return FIGHT + k * BAR


def build():
    dur = 68.0
    m = Fight(dur, "the new ones")
    r, n = m.r, m.n
    t = tline(dur)
    P = lambda name, at, pan=0.0, far=.04, fam=None: m.play(name, at, pan, far, fam or name)

    P("round_start", .3, 0, 0)                                     # 3 s, right into the building music
    P("whirlpool_flush", 5.0, -.5, .08, "towers"); P("whirlpool_dab", 6.7, -.5, .06, "towers"); P("lifeguard_whistle", 7.6, .5, .06, "towers")
    P("wave_start", bar(0) - 2.05, 0, 0)

    a = bar(1)                                                     # towers, 9 s
    P("decoy_wave", a, -.5, .05, "towers"); P("decoy_throw", a + 1.3, -.5, .05, "towers"); P("decoy_tomato", a + 1.8, -.1, .1, "towers")
    P("ramp_coach", a + 2.2, .5, .05, "towers"); P("ramp_launch", a + 3.6, 0, 0, "towers"); P("ramp_ooh", a + 4.2, .4, .05, "towers")
    P("lighthouse_horn", a + 5.8, -.3, .1, "towers"); P("lighthouse_burn", a + 6.7, -.1, .1, "towers"); P("lifeguard_guard", a + 7.4, .5, .08, "towers")

    b = bar(7)                                                     # weapons, two or three at a time, 13.5 s
    m.loop("ghost_loop", b, b + 4.4, -.4, .08, "weapons")
    P("ghost_start", b, -.4, .04, "weapons")
    for k in range(4): P("ghost_boo", b + 1.3 + .75 * k, (-.5, .4, -.2, .6)[k], .06, "weapons")
    for k in range(3): P("frost_sneeze", b + 1.7 + 1.5 * k, .1, .02, "weapons"); P("frost_break", b + 3.0 + 1.5 * k, .4, .06, "weapons")
    for k in range(12): P("flamingo_peck", b + 4.6 + .375 * k, (-.3, .3)[k % 2], .03, "weapons")
    P("flamingo_pump", b + 8.0, 0, .02, "weapons")
    for k in range(4): P("baby_fire", b + 5.4 + 1.2 * k, .2, .02, "weapons")
    m.loop("link_loop", b + 9, b + 13.3, .2, .05, "weapons"); P("link_cat", b + 9.1, .2, .02, "weapons")
    for k in range(6): P("link_zap", b + 9.9 + .5 * k, r.uniform(-.6, .6), .08, "weapons")
    m.loop("slick_loop", b + 9, b + 13.3, 0, .03, "weapons")
    for k in range(4): P("slick_slip", b + 10.1 + .8 * k, r.uniform(-.6, .6), .08, "weapons")

    c = bar(16)                                                    # the Dance floor on the bar, then the Kraken, 9 s
    m.loop("dance_loop", c, c + 6, .1, .03, "dance floor", fade=.05)
    for k in range(2): P("dance_drop", c - .5 + 3 * k, .1, .03, "dance floor")
    for k in range(5): P("kraken_dog", c + 5.6 + .55 * k, (-.6, .5, -.2, .7, 0)[k], .06, "kraken")

    q = bar(22)                                                    # the Golden Duck, 7.5 s
    m.loop("duck_quack_loop", q, q + 4.6, 0, 0, "duck", fade=.03)
    P("duck_offended", q + 2.1, 0, 0, "duck"); P("duck_leap", q + 4.6, 0, 0, "duck")

    k0 = bar(28)                                                   # King Kelvin
    P("king_entrance", k0, 0, .02, "king")
    P("king_wave", k0 + 6.0, 0, .02, "king"); m.loop("king_wave_loop", k0 + 8.1, k0 + 9.6, 0, .03, "king")
    down = k0 + 9.6
    P("king_wipeout", down, 0, .02, "king")

    for s in np.sort(r.uniform(bar(0), down, 260)):                # a crowd is beaten all the time
        if q + 4 < s < k0 + 3 or r.random() < .35: continue
        p, f = r.uniform(-.8, .8), r.uniform(.12, .4)
        P("surfer_bonk", s, p, f, "hits")
        if r.random() < .4: P("surfer_wipeout", s + .1, p, f, "hits")
        if r.random() < .10: P("surfer_voice_wipeout", s + .1, p, f, "hits")
        if r.random() < .25: P("xp_small", s + .6, 0, .05, "xp")
    m.run()

    keys = np.arange(bar(0), down, 2.6)
    rp = np.interp(t, np.concatenate([[0, bar(0)], keys + .5, [down + 1, down + 3, dur]]), np.concatenate([[.05, .2], .5 + .3 * r.random(len(keys)), [.3, .05, .05]]))
    zero = np.zeros(n)
    car = demo._engine(rp, np.clip(rp * 1.1 - .1, 0, 1), zero, zero, rp * .4, zero, zero, SR) * db(demo.ENGINE_DB)
    m.bus["engine"] = np.stack([car, car], axis=1)
    beach = demo.looped("effects/beach_loop.wav", n)
    crowd = demo.looped("effects/crowd_big.wav", n) * np.interp(t, [bar(0), bar(3), down, down + 2], [0, .8, .8, 0])
    m.bus["crowd"] = np.stack([beach, np.roll(beach, secs(23))], axis=1) + crowd[:, None]

    music = np.zeros((n, 2))
    u = np.arange(n) / SR
    fade = np.clip((down + .3 - u) / .3, 0, 1)                     # the king falls into silence
    s0 = secs(3.3)
    music[s0:] += demo.looped("music/music_build.wav", n - s0) * np.clip((bar(0) - u[s0:]) / .06, 0, 1)[:, None]
    f0 = secs(bar(0))
    for name, on in (("1_groove", 0), ("2_drive", 1), ("3_tune", 7), ("4_wild", 16), ("5_boss", 32)):
        music[f0:] += demo.looped(f"music/music_battle_{name}.wav", n - f0) * (np.clip((u[f0:] - bar(on)) / .05 + (on == 0), 0, 1) * fade[f0:])[:, None]
    duck = np.ones(n)
    for at, depth, l in ((c, -3, 5.8), (q + 5.6, -6, 2.6), (k0, -8, 5.8)):
        duck = np.minimum(duck, np.interp(u, [at - .1, at + .1, at + l, at + l + .5], [1, db(depth), db(depth), 1]))
    m.bus["music"] = music * duck[:, None]
    return m, down


def main():
    m, down = build()
    mix = sum(m.bus.values())[:secs(down + 8.4)]
    print(f"{m.played} effects played, {m.skipped} skipped by the limits, {m.most} at once at most")
    fams = [k for k in m.bus if k in m.starts]
    for k, v in standing_out(m, fams).items(): print(f"{k:18}{np.median(v):6.1f} dB over the rest, weak 20% {np.percentile(v, 20):6.1f}")
    out = limit(mix * db(-15 - integrated(mix)), -1.2)
    out[-secs(.8):] *= np.linspace(1, 0, secs(.8))[:, None]
    print(f"demo {len(out) / SR:.0f} s, {integrated(out):.1f} LUFS, peak {true_peak(out):.1f}")
    for k in range(0, len(out) - secs(4), secs(4)): print(f"{k / SR:3.0f} s {integrated(out[k:k + secs(4)]):6.1f}", end=" |")
    print()
    if "save" in sys.argv: save("demo/demo_new.wav", out)


if __name__ == "__main__":
    quiet()
    main()
