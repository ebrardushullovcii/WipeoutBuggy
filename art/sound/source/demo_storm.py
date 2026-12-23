"""Two late waves with everything from the last round: a fight on the coast, and the storm tide with the flood behind it.
Both obey the README, and measure how clearly each sound stands out.
python demo_storm.py coast|tide [save]"""
import sys
import demo
import fight
from core import *
from fight import Fight, WEAPONS, _groups, standing_out

BAR = 1.5


# ---------------------------------------------------------------- the eleven newest evolutions, as weapons

def strike(m, dur):
    for s in _groups(m, 2.6, dur, .5):
        m.play("strike_lane", s, 0, .04, "Strike!")
        for b in range(2):
            m.play("strike_ball", s + .7 + .3 * b, (-.4, .4)[b], .10, "Strike!")
            for k in range(4): m.play("strike_pin", s + 1.2 + .16 * k + .2 * b, m.r.uniform(-.6, .6), .12, "Strike!")
        if m.r.random() < .3: m.play("strike_sign", s + 1.9, 0, .06, "Strike!")


def cling(m, dur):
    m.loop("link_loop", 1, dur - 1, .2, .08, "Static Cling", .9)
    for s in _groups(m, .55, dur, 1.2):
        for b in range(2): m.play("cling_peg", s + .11 * b, m.r.uniform(-.6, .6), .12, "Static Cling")
        if m.r.random() < .15:
            for b in range(4): m.play("cling_drop", s + .3 + .1 * b, m.r.uniform(-.6, .6), .12, "Static Cling")


def catching(m, dur):
    for s in _groups(m, 1.05, dur, .4):
        m.play("frost_sneeze", s, 0, .04, "It's Catching"); m.play("catching_achoo", s + .3, m.r.uniform(-.6, .6), .10, "It's Catching")
        m.play("catching_leap", s + 1.0, m.r.uniform(-.6, .6), .12, "It's Catching"); m.play("catching_nose", s + 1.6, m.r.uniform(-.6, .6), .12, "It's Catching")
        if m.r.random() < .5: m.play("catching_melt", s + 2.4, m.r.uniform(-.6, .6), .12, "It's Catching")


def juggle(m, dur):
    m.loop("juggle_loop", 1.5, dur - 1.5, 0, .03, "Juggling Act")
    for s in _groups(m, 2.0, dur, 2.5): m.play("juggle_grab", s, m.r.uniform(-.4, .4), .06, "Juggling Act"); m.play("juggle_throw", s + .9, m.r.uniform(-.4, .4), .06, "Juggling Act")


def synchro(m, dur):
    for s in _groups(m, 8, dur, 1.0):
        m.play("synchro_pool", s, .3, .08, "Synchronised Sharks"); m.loop("synchro_loop", s + .7, min(s + 5.2, dur), .3, .08, "Synchronised Sharks")
        m.play("synchro_leap", s + 5.2, .3, .08, "Synchronised Sharks"); m.play("synchro_close", s + 7.2, .3, .08, "Synchronised Sharks")


def gift(m, dur):
    for s in _groups(m, 4.5, dur, .6):
        m.play("harpoon_fire", s, 0, .02, "Gift Wrap"); m.play("gift_laps", s + .6, .3, .10, "Gift Wrap"); m.play("gift_ties", s + 1.8, .3, .10, "Gift Wrap")
        m.loop("gift_drag_loop", s + 2.4, min(s + 4.0, dur), 0, .08, "Gift Wrap", fade=.1); m.play("gift_opens", s + 4.0, 0, .08, "Gift Wrap")


def bouncy(m, dur):
    for s in _groups(m, 11, dur, .8):
        q = "Bouncy Whale"
        m.play("whale_fall", s, .3, .12, q); m.play("whale_flop", s + 1.0, .3, .12, q); m.play("bouncy_rolls", s + 1.7, .3, .12, q); m.loop("bouncy_snore_loop", s + 3.2, min(s + 9.2, dur), .3, .12, q)
        for k in range(8): m.play("bouncy_bounce", s + 3.5 + .7 * k, .3, .12, q)
        m.play("bouncy_jump", s + 5.0, .1, .04, q); m.play("bouncy_wakes", s + 9.2, .3, .12, q)


def dayout(m, dur):
    m.loop("dayout_walk_loop", 1, dur - 1, -.3, .06, "Day Out")
    for s in _groups(m, 1.4, dur, .5):
        for b in range(2): m.play("baby_fire", s + .4 * b, -.3, .06, "Day Out")
        if m.r.random() < .25: m.play("dayout_lands", s + .6, -.3, .06, "Day Out")
        if m.r.random() < .2: m.play("dayout_carry", s + 1.0, -.2, .05, "Day Out")


def grabby(m, dur):
    for s in _groups(m, 3.6, dur, .4):
        m.play("grabby_rises", s, 0, .04, "Grabby Water"); m.play("grabby_grabs", s + .7, 0, .05, "Grabby Water"); m.play("grabby_dizzy", s + 2.4, .2, .08, "Grabby Water"); m.play("grabby_sinks", s + 3.2, 0, .05, "Grabby Water")


def mirrors(m, dur):
    m.loop("laser_loop", 1, dur - 1, 0, .04, "Hall of Mirrors")
    for s in _groups(m, .9, dur, 1.2):
        m.play("mirrors_beam", s, 0, .05, "Hall of Mirrors")
        for b in range(2): m.play("mirrors_dazzled", s + .2 + .17 * b, m.r.uniform(-.6, .6), .12, "Hall of Mirrors")
        if m.r.random() < .15: m.play("mirrors_flip", s + .5, 0, .03, "Hall of Mirrors")


def spare(m, dur):
    m.loop("spare_run_loop", 1, dur - 1, -.2, .08, "Spare Sheets")
    for s in _groups(m, .75, dur, 1.2):
        m.play("spare_catch", s, m.r.uniform(-.6, .6), .10, "Spare Sheets"); m.play("spare_boo", s + .3, m.r.uniform(-.6, .6), .10, "Spare Sheets")
        if m.r.random() < .4: m.play("spare_vanish", s + .5, m.r.uniform(-.6, .6), .10, "Spare Sheets")


NEW = {"Strike!": strike, "Static Cling": cling, "It's Catching": catching, "Juggling Act": juggle, "Synchronised Sharks": synchro, "Gift Wrap": gift,
       "Bouncy Whale": bouncy, "Day Out": dayout, "Grabby Water": grabby, "Hall of Mirrors": mirrors, "Spare Sheets": spare}


def join(m, names, a, b, step):
    """The weapons join in one after the other, from second a, and stop at b."""
    for k, w in enumerate(names):
        q, old = len(m.queue), {f: x.copy() for f, x in m.bus.items()}
        NEW[w](m, b - a)
        m.queue[q:] = [(at + a, *rest) for at, *rest in m.queue[q:] if at > step * k]
        if w in m.bus:                                             # its loops, moved the same way
            x = np.zeros((m.n, 2)); l = secs(b - a); x[secs(a):secs(a) + l] = m.bus[w][:l]
            x *= np.clip((np.arange(m.n) / SR - a - step * k) / .3, 0, 1)[:, None]
            m.bus[w] = x; m.starts[w] = [(s + a, d) for s, d in m.starts[w] if s > step * k]


def ground(m, go, end, place, music, layers, hits, ducks):
    """Engine, crowd, sea and music."""
    n, r = m.n, m.r
    dur = n / SR
    for s in np.sort(r.uniform(go + 1, end - 1, hits)):
        p, f = r.uniform(-.8, .8), r.uniform(.1, .4)
        m.play("surfer_bonk", s, p, f, "hits")
        if r.random() < .4: m.play("surfer_wipeout", s + .1, p, f, "hits")
        if r.random() < .1: m.play("surfer_voice_wipeout", s + .1, p, f, "voices")
        if r.random() < .25: m.play("xp_small", s + .6, 0, .05, "xp")
    m.run()
    u = np.arange(n) / SR
    keys = np.arange(go, end, 2.6)
    rp = np.interp(u, np.concatenate([[0, go], keys + .5, [end, end + 3, dur + 3]]), np.concatenate([[.05, .2], .5 + .35 * r.random(len(keys)), [.5, .1, .05]]))
    z = np.zeros(n)
    car = demo._engine(rp, np.clip(rp * 1.1 - .1, 0, 1), z, z, rp * .4, z, z, SR) * db(demo.ENGINE_DB)
    m.bus["engine"] = np.stack([car, car], axis=1)
    sea = demo.looped(f"effects/{place}.wav", n)
    crowd = demo.looped("effects/crowd_big.wav", n) * np.interp(u, [go, go + 5, end - 1, end], [0, .9, .9, 0])
    m.bus["crowd"] = (sea if sea.ndim == 2 else np.stack([sea, np.roll(sea, secs(7))], axis=1)) + (crowd if crowd.ndim == 2 else crowd[:, None])
    y = np.zeros((n, 2))
    a = secs(go)
    for name, on in layers: y[a:] += demo.looped(f"music/music_{music}_{name}.wav", n - a) * (np.clip((u[a:] - go - on * BAR) / .05 + (on == 0), 0, 1) * np.clip((end - .4 - u[a:]) / .06, 0, 1))[:, None]
    duck = np.ones(n)
    for at, depth, l in ducks: duck = np.minimum(duck, np.interp(u, [at - .05, at + .05, at + l, at + l + .5], [1, db(depth), db(depth), 1]))
    m.bus["music"] = y * duck[:, None]
    return m


# ---------------------------------------------------------------- scene 1: the coast

def coast():
    m = Fight(66.0, "storm coast")
    go, end = 3.0, 62.0
    P = lambda fam, name, at, pan=0.0, far=.06: m.play(name, go + at, pan, far, fam)
    L = lambda fam, name, a, b, pan=0.0, far=.06: m.loop(name, go + a, go + b, pan, far, fam)
    join(m, ("Strike!", "Static Cling", "It's Catching", "Juggling Act", "Synchronised Sharks", "Gift Wrap"), go, end - 1, 5)
    P("the driver", "nana_nitro_start", -2.4, 0, 0)
    P("lullaby", "lullaby_song", 4, -.4, .08); P("lullaby", "lullaby_sleeps", 7.05, -.3, .08); L("lullaby", "lullaby_snore_loop", 8, 11, -.3, .08); P("lullaby", "lullaby_wakes", 11, -.3, .08)
    for k in range(3): P("melons", "melon_throw", 9 + 1.3 * k, .5, .12); P("melons", "melon_flies", 9.5 + 1.3 * k, .3, .05); P("melons", "melon_tank", 11.5 + 1.3 * k, .1, .03)
    P("hitchhikers", "hitch_hey", 15, .4)
    for k in range(3): P("hitchhikers", "hitch_on", 15.8 + 1.1 * k, 0, .02)
    L("hitchhikers", "hitch_ride_loop", 16.5, 20, 0, .03); P("hitchhikers", "hitch_off", 20, 0, .02)
    P("twins", "twins_one_down", 17.5, -.5); P("twins", "twins_waking", 18.2, -.5); P("twins", "twins_hug", 23, -.5)
    P("worried mum", "worrier_dresses", 21.5, .4); P("worried mum", "worrier_spits", 23, .4); P("worried mum", "worrier_swings", 25, .2); P("worried mum", "worrier_down", 26.2, .2)
    P("comber", "comber_full", 27, -.5); P("comber", "comber_bursts", 29.5, -.4); P("sandcastle", "builder_opens", 30.8, .5); P("sandcastle", "builder_breaks", 33, .4); P("balloons", "balloon_pops", 31.8, -.4); P("balloons", "balloon_falls", 32.0, -.4); P("sneaker", "sneak_caught", 34.4, -.3)
    L("tire", "tire_loop", 28, 32.5, -.2, .1); P("tire", "tire_rammed", 32.5, -.2)
    for name, at, p in (("dunk_attack", 13, .5), ("walter_slaps", 24, -.4), ("zapper_attack", 35, .4), ("samples_attack", 41.5, -.4), ("globe_attack", 6, .5), ("hairday_attack", 48, .4)): P("merged towers", name, at, p, .10)
    P("merged towers", "carwash_attack", 28.6, .3, .1); P("merged towers", "eel_spin", 50.5, -.3, .1)
    for k in range(3): P("tower guests", "dunk_wet", 14.8 + .3 * k, .5, .1); P("tower guests", "samples_stuck", 44 + .5 * k, -.4, .1); P("tower guests", "samples_free", 47.7 + .08 * k, -.4, .1); P("tower guests", "zapper_lured", 34.6 + .4 * k, .4, .1)
    P("Max Volume", "max_talks", 3, .5, .1); P("Max Volume", "max_points", 21.5, .5, .1); P("Max Volume", "max_band", 22.3, .3, .1); P("Max Volume", "max_tape_throw", 38, .4, .06); P("Max Volume", "max_tape_lands", 39, .3, .06); P("Max Volume", "max_tape_plays", 39.8, .3, .08); P("Max Volume", "max_on_air", 46.0, .4, .06)
    P("the goat", "board_fling", 36, 0, 0); P("the goat", "goat_flies", 36.1, 0, .03); P("the goat", "goat_lands", 37.6, -.2); L("the goat", "goat_run_loop", 38, 42, -.3, .08)
    for k in range(3): P("the goat", "goat_butts", 38.8 + 1.2 * k, -.3, .08)
    P("the goat", "goat_leaves", 42.2, -.4)
    P("merge effects", "jackpot", 52.6, 0, 0); P("merge effects", "pitstop_go", 43.5, .2, .06); P("merge effects", "ole_throw", 26.8, 0, .02); P("merge effects", "ole_lands", 29.0, 0, .0)
    m.play("wave_start", go - 2.05, family="signals"); m.play("wave_clear", end - .4, family="signals")
    return ground(m, go, end, "beach_loop", "battle", (("1_groove", 0), ("2_drive", 0), ("3_tune", 4), ("4_wild", 14)), 330, ((go + 52.6, -6, 3.0),))


# ---------------------------------------------------------------- scene 2: the storm tide, and then the flood

def tide():
    m = Fight(96.0, "storm tide")
    P = lambda fam, name, at, pan=0.0, far=.0: m.play(name, at, pan, far, fam)
    # the coast: he stands up at 1.0 and sits down at 15
    P("storm tide", "barry_puffs", .1, -.3, .04); P("storm tide", "tide_ooh", 1.0, .3); P("storm tide", "tide_rises", 1.0)
    for k in range(5):
        a = 16 + 3.5 * k
        m.loop("tide_wave_loop", a, a + 9, (-.5, .5)[k % 2], .10, "waves", (1, 1.08)[k % 2]) if k < 2 else None
        P("waves", "tide_wave_breaks", a + 9, (-.5, .5)[k % 2], .06)
    for s in np.arange(20, 38, .8): P("sweeps", "tide_sweep", s, m.r.uniform(-.6, .6), .06)
    P("munching", "tide_munch", 18, .4); P("munching", "tide_munch", 29, .4)
    P("storm tide", "tide_score", 40.4, .2); P("storm tide", "tide_laughs", 41.9, .2)
    for k in range(26): P("popcorn", "popcorn_lands", 42.6 + .13 * k, m.r.uniform(-.8, .8), m.r.uniform(.02, .25))
    P("storm tide", "barry_deflates", 46.2, -.3, .04)
    # Redwater: the drop falls at 50, the water is up at 67
    P("the flood", "flood_plip", 49.5); P("the flood", "flood_rises", 52.5); P("the flood", "regatta_wakes", 64.5, -.2, .03); P("the flood", "regatta_starts", 67.5, .2, .02)
    for k in range(3): m.loop("regatta_loop", 69, 80, (-.5, .1, .6)[k], (.05, .10, .15)[k], "boats", (1, 1.07, .94)[k])
    for k, (name, at) in enumerate((("regatta_knocks", 70.5), ("regatta_head", 72), ("regatta_chest", 74), ("regatta_jump", 76), ("regatta_knocks", 77.5), ("regatta_head", 78.5))): P("regatta", name, at, (-.3, .3)[k % 2], .03)
    for s in np.arange(69, 80, .9): P("bathers", "river_splash", s, m.r.uniform(-.7, .7), .10)
    P("the flood", "flood_slurps", 80.5); P("the flood", "flood_hiccup", 92.2)
    q = len(m.queue)
    join(m, ("Bouncy Whale", "Day Out", "Grabby Water", "Hall of Mirrors", "Spare Sheets"), 16, 39.5, 1.0)
    ground(m, 16, 40, "beach_loop", "battle", (("1_groove", 0), ("2_drive", 0), ("4_wild", 0), ("5_boss", 0)), 130, ())
    n = m.n; u = np.arange(n) / SR; a = secs(69.0)
    sand = demo.looped("effects/redwater_loop.wav", n); sand = sand if sand.ndim == 2 else np.stack([sand, np.roll(sand, secs(7))], axis=1)
    m.bus["crowd"] = m.bus["crowd"] * np.interp(u, [47, 49.3], [1, 0])[:, None] + sand * np.interp(u, [47, 49, 53, 55], [0, .25, .25, 1])[:, None]
    for name in ("1_groove", "2_drive", "3_tune"): m.bus["music"][a:] += demo.looped(f"music/music_redwater_{name}.wav", n - a) * np.clip((80.2 - u[a:]) / .3, 0, 1)[:, None]
    e = np.interp(u, [46, 48.5, 68, 69, 80, 81], [1, 0, 0, 1, 1, 0]); m.bus["engine"] *= e[:, None]                     # you stand still and look up
    return m


def main():
    for what, build in (("coast", coast), ("tide", tide)):
        if what not in sys.argv: continue
        m = build()
        mix = sum(m.bus.values())
        print(f"{what}: {m.played} effects played, {m.skipped} skipped by the limits, {m.most} at once at most")
        for k, v in sorted(standing_out(m, [k for k in m.bus if k in m.starts]).items(), key=lambda q: -np.median(q[1])): print(f"{k:20}{np.median(v):6.1f} dB typical, weak 20% {np.percentile(v, 20):6.1f}, heard {np.mean(v > 0):4.0%}")
        out = limit(mix * db(-15 - integrated(mix)), -1.2)
        out[-secs(1.5):] *= np.linspace(1, 0, secs(1.5))[:, None]
        print(f"whole mix {integrated(mix):.1f} LUFS. demo {len(out) / SR:.0f} s, {integrated(out):.1f} LUFS, peak {true_peak(out):.1f}")
        if "save" in sys.argv: save(f"demo/demo_{'storm' if what == 'tide' else 'late_coast'}.wav", out)


if __name__ == "__main__":
    quiet()
    main()
