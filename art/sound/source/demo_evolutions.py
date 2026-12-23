"""The jingle, then the first ten mini evolutions, five seconds each, over quiet battle music."""
import sys
import demo
from core import *
from fight import Fight, standing_out

STEP = 5.0


def build():
    m = Fight(2 + 10 * STEP + 1.5, "evolved")
    n = m.n
    k = iter(range(10))
    here = lambda: 2.0 + STEP * next(k)

    def P(fam, *what):
        a = here()
        for name, at, *more in what:
            if name.endswith("_loop"): m.loop(name, a + at, a + more[0], .1, .03, fam, fade=.2)
            else: m.play(name, a + at, more[0] if more else 0.0, .03, fam)
    m.play("evolve", .4, 0, 0, "jingle")
    P("dinosaur boots", ("boots_drop", 0), *[("boots_step", .8 + .6 * q, (-.3, .3)[q % 2]) for q in range(4)], ("boots_leave", 3.2))
    P("angry palm", ("mortar_land", 0), ("palm_grow", .05), ("palm_throw", 1.3, -.2), ("mortar_land", 2.2, -.5), ("palm_throw", 2.2, .2), ("palm_grumble", 3.0), ("palm_leave", 3.7))
    P("joyride", ("joyride_loop", 0, 4.9), ("joyride_scoop", .8), ("joyride_tip", 2.7), ("surfer_bonk", 4.0, .2), ("surfer_bonk", 4.2, -.2))
    P("walkabout", ("walkabout_rise", 0), ("walkabout_loop", .8, 3.7), ("walkabout_gulp", 1.8), ("walkabout_leave", 3.4))
    P("finders keepers", ("thief_grab", 0, -.4), ("thief_victim", .7, -.3), ("thief_grab", 1.5, .4), ("thief_victim", 2.1, .4), ("thief_drop", 3.2, .2), ("thief_board", 4.2, .3))
    P("wobbly tower", ("wobbly_build", 0), ("wobbly_loop", 1.7, 3.1), ("wobbly_snap", 2.2), ("wobbly_fall", 2.9))
    P("frying pan", ("pan_closes", 0), ("pan_sizzle_loop", .3, 4.6), ("pan_butter_drop", .8), ("surfer_voice_hot", 1.9, -.4), ("surfer_voice_hot", 2.4, .4), ("pan_butter_melt", 2.8), ("pan_gone", 4.3))
    P("walkies", ("fluffy_appear", 0), ("fluffy_loop", 1.2, 3.6), ("fluffy_lead", 1.9), ("fluffy_bark", 2.5), ("fluffy_shake", 3.4))
    P("sticky ball", ("sticky_loop", 0, 3.3), *[("sticky_stick", .5 + .38 * q, (-.4, .4)[q % 2]) for q in range(6)], ("sticky_full", 2.8), ("sticky_burst", 3.63))
    P("dizzy board", ("boomerang_throw", 0), ("dizzy_unfold", .5), ("dizzy_loop", 1.1, 3.3), ("dizzy_blown", 1.5, -.5), ("dizzy_blown", 2.0, .5), ("dizzy_blown", 2.5, .1), ("dizzy_sick", 3.1), ("boomerang_catch", 4.7))
    m.run()
    u = np.arange(n) / SR
    m.bus["music"] = sum(demo.looped(f"music/music_battle_{q}.wav", n) for q in ("1_groove", "2_drive")) * db(-4) * np.interp(u, [0, .3, u[-1] - 1.5, u[-1]], [0, 1, 1, 0])[:, None]
    return m


def main():
    m = build()
    mix = sum(m.bus.values())
    fams = [k for k in m.bus if k in m.starts]
    for k, v in standing_out(m, fams).items(): print(f"{k:18}{np.median(v):6.1f} dB over the music, {integrated(m.bus[k]):6.1f} LUFS")
    out = limit(mix * db(-15 - integrated(mix)), -1.2)
    print(f"demo {len(out) / SR:.0f} s, {integrated(out):.1f} LUFS, peak {true_peak(out):.1f}")
    if "save" in sys.argv: save("demo/demo_evolutions.wav", out)


if __name__ == "__main__":
    quiet()
    main()
