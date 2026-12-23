"""The finale of the giant dam on its real times: one falling lake (18 s), then the end of the fight and the last 42 seconds, art/map-dam/finale.md."""
import sys
import demo
from core import *
from fight import Fight, standing_out
from library import files

ZERO = 21.3                                                        # the moment the king is beaten
RINGS = (12, 16, 20, 24, 26, 28)
LIFTS = ((14, 1), (18, 0), (22, 3), (30, 5), (32, 4), (34, 2))         # second and who: the order in last-ride.json


def build():
    dur = ZERO + 50.5
    m = Fight(dur, "finale")
    n, r = m.n, m.r
    u = np.arange(n) / SR
    P = lambda name, at, pan=0.0, far=0.0, fam=None: m.play(name, at, pan, far, fam or name)

    def exact(name, at, version=0, cut=None, gain=1.0, pan=0.0):
        """One certain version, at its true pitch, on the sample."""
        x = load(files(m_by[name])[version]) * gain
        if cut: x = x[:secs(cut)]; x[-secs(.02):] *= np.linspace(1, 0, secs(.02))
        m.into(name, x, at, pan); m.starts.setdefault(name, []).append((at, min(len(x) / SR, 1.2)))
    m_by = demo.BY

    # ---- one falling lake
    exact("dam_horn", .4); exact("king_sip", 1.4); exact("lake_falls", 2.4)
    exact("road_open", 14.4); exact("king_burp", 16.4, 1)
    fall = np.interp(u, [2.4, 14.4, 17.6, 18.6], [0, 1, 1, 0])
    a, b = demo.looped("effects/far_wave_2_loop.wav", n), demo.looped("effects/far_wave_3_loop.wav", n)
    quiet_ = np.interp(u, [0, .3, 17.6, 18.6], [0, 1, 1, 0])
    m.bus["far wave"] = ((a * (1 - fall) + b * fall) * quiet_)[:, None] * np.ones(2)
    beach = demo.looped("effects/beach_loop.wav", n) * quiet_
    m.bus["beach"] = np.stack([beach, np.roll(beach, secs(23))], axis=1)

    # ---- the last three seconds of the fight
    for k in range(6): P("king_plug" if k % 2 == 0 else "king_hit", ZERO - 2.8 + .45 * k, .1, .02, "fight")
    P("king_hurt", ZERO - 1.5, .1, .02, "fight")
    for k in range(26): P("surfer_bonk", ZERO - 3.1 + .115 * k, r.uniform(-.8, .8), r.uniform(.1, .35), "fight")
    crowd = demo.looped("effects/crowd_big.wav", n) * np.interp(u, [ZERO - 3.6, ZERO - 3, ZERO - .02, ZERO + .15], [0, 1, 1, 0])
    m.bus["crowd"] = crowd[:, None] * np.ones(2)
    music = sum(demo.looped(f"music/music_battle_{k}.wav", n) for k in ("1_groove", "2_drive", "3_tune", "5_boss"))
    m.bus["music"] = np.roll(music, secs(ZERO - 3.0), axis=0) * np.interp(u, [ZERO - 3.03, ZERO - 3.0, ZERO, ZERO + .04], [0, 1, 1, 0])[:, None]

    # ---- he is beaten
    z = lambda s: ZERO + s
    exact("king_wipeout", z(0)); exact("ultimate_wave_breaks", z(2.4))
    x = load("music/music_ride.wav"); m.bus["music"][secs(z(7.6)):secs(z(7.6)) + len(x)] += x
    m.loop("ride_board_loop", z(7.6), z(38.6), 0, 0, "board", fade=.3)
    hole = demo.looped("effects/plughole_loop.wav", n) * np.interp(u, [z(9), z(14), z(17), z(24)], [0, .5, .5, 0])
    m.bus["plughole"] = np.stack([hole * .6, hole], axis=1)
    for k in range(7): P("ride_cheer", z(11.6 + 1.4 * k), (-.7, .6)[k % 2], .06, "cheering")
    for k in range(5): P("tsunami_ride", z(12.3 + 1.7 * k), r.uniform(-.8, .8), .08, "cheering")
    for k, s in enumerate(RINGS): exact("ride_ring", z(s), k)
    for s, k in LIFTS: exact("ride_lift_call", z(s - 1.9), k, gain=.8, pan=(-.4, .4)[k % 2]); exact("ride_lift_jump", z(s - .5), k)
    for k in range(7): P("ride_awning", z(27.0 + .27 * k), (-.8, .8)[k % 2], .03, "awnings")
    exact("tank_happy", z(31.2), pan=.4); m.loop("king_float_loop", z(31.4), z(34.2), -.6, .08, "king floats by", fade=.6)
    exact("dam_cracks", z(35.0)); exact("dam_bursts", z(38.6), cut=1.0); exact("guard_snore", z(39.02), 0, cut=.58, gain=1.3, pan=-.3)
    exact("camera_click", z(39.6))
    x = load("music/music_win.wav"); a = secs(z(41.8)); x = x[:n - a]; m.bus["music"][a:a + len(x)] += x
    m.run()
    return m


def main():
    m = build()
    mix = sum(m.bus.values())
    fams = [k for k in m.bus if k in m.starts]
    for k, v in standing_out(m, fams).items(): print(f"{k:24}{np.median(v):6.1f} dB over the rest, weak 20% {np.percentile(v, 20):6.1f}")
    out = limit(mix * db(-15 - integrated(mix)), -1.2)
    out[-secs(1.2):] *= np.linspace(1, 0, secs(1.2))[:, None]
    print(f"demo {len(out) / SR:.0f} s, {integrated(out):.1f} LUFS, peak {true_peak(out):.1f}")
    for k in range(0, len(out) - secs(3), secs(3)): print(f"{k / SR:3.0f} s {integrated(out[k:k + secs(3)]):6.1f}", end=" |")
    print()
    if "save" in sys.argv: save("demo/demo_finale.wav", out)


if __name__ == "__main__":
    quiet()
    main()
