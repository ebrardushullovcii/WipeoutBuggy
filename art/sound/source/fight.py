"""Plays a late fight and measures whether every sound still has room.

python fight.py              six weapons at a time, all combinations that matter
The rates come from the game's weapon_levels.csv, level 3 to 5."""
import itertools, os, sys
import demo
import library
from core import *

demo.BY = BY = {e["name"]: e for e in library.LIST}


class Fight(demo.Mixer):
    """A mixer that keeps every family of sounds on its own track."""

    def __init__(self, dur, seed="fight"):
        super().__init__(dur)
        self.r = rng(seed)
        self.bus, self.now, self.starts = {}, None, {}
        self.family = {}

    def play(self, name, at, pan=0.0, far=0.0, family=None, pitch=1.0):
        self.queue.append((at, name, pan, far, family or name, pitch))

    def run(self):
        busy, last, pick, everything = {}, {}, {}, []
        self.most = 0
        for at, name, pan, far, fam, pitch in sorted(self.queue):
            e = BY[name]
            now = [t for t in busy.get(name, []) if t > at]
            every = [t for t in everything if t > at]
            full = len(every) >= 24 and e["prio"] != "high"         # 24 voices in total, only important ones may go over
            self.most = max(self.most, len(every))
            if at < 0 or full or len(now) >= e["voices"] or at - last.get(name, -9) < e["gap"] / 1000:
                self.skipped += 1
                continue
            fs = library.files(e)
            v = self.r.integers(len(fs))
            if len(fs) > 1 and v == pick.get(name):
                v = (v + 1) % len(fs)
            pick[name], last[name] = v, at
            x = self.cache.setdefault(fs[v], load(fs[v]))
            sp = pitch * (1 + self.r.uniform(-1, 1) * e["pitch"] / 100)
            x = np.interp(np.arange(0, len(x) - 1, sp), np.arange(len(x)), x)
            if far:
                x = lp(x, 16000 * (1 - far) ** 1.5 + 1500, 1) * db(-15 * far)
            busy[name] = now + [at + len(x) / SR]
            everything = every + [at + len(x) / SR]
            self.starts.setdefault(fam, []).append((at, len(x) / SR))
            self.into(fam, x, at, pan)
            self.played += 1

    def into(self, fam, x, at, pan=0.0):
        out = self.bus.setdefault(fam, np.zeros((self.n, 2)))
        a = (pan * .8 + 1) * np.pi / 4
        add(out, np.stack([x * np.cos(a), x * np.sin(a)], axis=1) * 2 ** .5 * .84, at)

    def loop(self, name, a, b, pan=0.0, far=0.0, family=None, pitch=1.0, fade=.25):
        """A loop from second a to b."""
        x = load(library.files(BY[name])[0])
        n = secs(b - a)
        k = np.arange(n) * pitch % len(x)
        y = np.interp(k, np.arange(len(x) + 1), np.append(x, x[0]))
        y *= np.clip(np.arange(n) / secs(fade), 0, 1) * np.clip((n - np.arange(n)) / secs(fade), 0, 1)
        if far:
            y = lp(y, 16000 * (1 - far) ** 1.5 + 1500, 1) * db(-15 * far)
        self.into(family or name, y, a, pan)
        self.starts.setdefault(family or name, []).extend((s, 1.0) for s in np.arange(a, b - 1, 1.0))


# One entry per weapon: what it does during `dur` seconds. m is the Fight, r its dice.
def _groups(m, every, dur, start):
    s = start
    while s < dur - 2:
        yield s
        s += every * m.r.uniform(.97, 1.03)


def personal_wave(m, dur):
    for s in _groups(m, 1.4, dur, .3): m.play("personal_wave_big", s, 0, .04, "personal wave")


def shark_pack(m, dur):
    for s in _groups(m, .88, dur, .5):
        for _ in range(4): m.play("shark_bite", s + m.r.uniform(0, .5), m.r.uniform(-.7, .7), m.r.uniform(.02, .15), "shark pack")


def beach_ball(m, dur):
    for s in _groups(m, 2.6, dur, .9):
        for b in range(2):
            m.play("ball_throw", s + .1 * b, 0, .02, "beach ball")
            at = s + .45 + .1 * b
            for k in range(7):
                m.play("ball_bounce", at, m.r.uniform(-.6, .6), m.r.uniform(.05, .3), "beach ball", max(.6, .95 ** k))
                at += m.r.uniform(.22, .42)


def coconut_mortar(m, dur):
    for s in _groups(m, 2.9, dur, 1.3):
        for b in range(2):
            m.play("mortar_fire", s + .12 * b, 0, .02, "coconut mortar")
            m.play("mortar_land", s + 1.5 + .15 * b, m.r.uniform(-.7, .7), m.r.uniform(.15, .45), "coconut mortar")
        m.play("mortar_fall", s + .9, 0, .2, "coconut mortar")


def duck_army(m, dur):
    m.loop("duck_march_loop", 1, dur - 1, .1, .05, "duck army")
    for s in _groups(m, 3.3, dur, 1.0):
        for b in range(5):
            m.play("duck_out", s + .1 * b, .1, .02, "duck army")
            m.play("duck_boom", s + 1.2 + .23 * b + m.r.uniform(0, .2), m.r.uniform(-.8, .8), m.r.uniform(.08, .25), "duck army")


def boomerang(m, dur):
    for s in _groups(m, 2.1, dur, .7):
        for b in range(2):
            m.play("boomerang_throw", s + .1 * b, 0, .02, "boomerang")
            m.loop("boomerang_loop", s + .15, min(s + 1.7, dur), (-.5, .5)[b], .12, "boomerang", (1, 1.06)[b])
            m.play("boomerang_catch", s + 1.7 + .1 * b, 0, .02, "boomerang")


def whale(m, dur):
    for s in _groups(m, 9, dur, 2.0):
        p, f = m.r.uniform(-.5, .5), .2
        m.play("whale_fall", s, p, f, "whale")
        m.play("whale_flop", s + 1.0, p, f, "whale")
        m.play("whale_exit", s + 2.93, p, f, "whale")


def tornado(m, dur):
    for s in _groups(m, 7, dur, 1.5):
        m.loop("washer_loop", s - 1, min(s + 5, dur), 0, .02, "tornado")
        m.play("tornado_start", s, .2, .1, "tornado")
        m.loop("tornado_loop", s + .9, min(s + 5.9, dur), .4, .15, "tornado", fade=.3)
        m.play("tornado_end", s + 5.7, .5, .2, "tornado")


def bubbles_(m, dur):
    for s in _groups(m, 2.1, dur, 1.1):
        m.play("bubble_blow", s, .3, .02, "bubble blower")
        for _ in range(4): m.play("bubble_pop", s + 1.9 + m.r.uniform(0, .6), m.r.uniform(-.7, .7), m.r.uniform(.05, .25), "bubble blower")


def meteor(m, dur):
    for s in _groups(m, 6.5, dur, 2.6):
        m.play("meteor_fall", s - .5, .3, .15, "meteor landing")
        m.play("meteor_land", s, 0, .02, "meteor landing")
        m.play("meteor_land", s + .25, .3, .2, "meteor landing")
        if m.r.random() < .4: m.play("meteor_rex", s + .3, 0, .02, "meteor landing")


def fire(m, dur):
    for s in _groups(m, 9, dur, .8):
        m.play("fire_start", s, 0, .02, "fire trail")
        m.loop("fire_loop", s + .2, min(s + 8, dur), -.1, .05, "fire trail", fade=.4)
        for k in range(5): m.play("surfer_voice_hot", s + 1 + 1.2 * k, m.r.uniform(-.6, .6), .15, "fire trail")


def pinball(m, dur):
    for s in _groups(m, 1.6, dur, .4):
        m.play("pinball_fire", s, 0, .02, "pinball")
        for b in range(5):
            at = s + .7 + .1 * b
            for k in range(7):
                p, f = m.r.uniform(-.8, .8), m.r.uniform(.05, .35)
                m.play("pinball_bonk" if b > 2 else "pinball_bounce", at, p, f, "pinball")
                if m.r.random() < .6: m.play("pinball_bumper", at + .02, p, f, "pinball")
                if m.r.random() < .3: m.play("pinball_kid", at + .3, p, f, "pinball")
                at += m.r.uniform(.3, .6)


def tsunami(m, dur):
    for s in _groups(m, 1.5, dur, .3):
        m.play("tsunami_wave", s, 0, .02, "tsunami")
        if m.r.random() < .2: m.play("tsunami_cheer", s + .6, 0, .1, "tsunami")
        if m.r.random() < .5: m.play("tsunami_ride", s + .7, m.r.uniform(-.7, .7), .15, "tsunami")


def speakers(m, dur):
    k = 1
    while k * .75 < dur - 1:                                       # every second beat of the music
        m.play("speaker_beat", k * .75, 0, .02, "loud speakers")
        if m.r.random() < .25: m.play("speaker_loud", k * .75 + .1, m.r.uniform(-.7, .7), .12, "loud speakers")
        k += 1


def disco(m, dur):
    for s in np.arange(1.5, dur - 5, 6.0):
        m.play("disco_start", s - 1.125, .2, .05, "disco ball")
        m.loop("disco_loop", s, s + 2.25, .2, .05, "disco ball", fade=.05)
        for k in range(5): m.play("disco_voice", s + .375 * (1 + k), m.r.uniform(-.7, .7), .12, "disco ball")
        m.play("disco_end", s + 2.25, .2, .05, "disco ball")


def harpoon(m, dur):
    for s in _groups(m, 2.3, dur, .6):
        for b in range(2):
            m.play("harpoon_fire", s + .1 * b, 0, .02, "harpoon")
            m.play("harpoon_bite", s + .55 + .12 * b, m.r.uniform(-.6, .6), .12, "harpoon")
        m.loop("harpoon_drag_loop", s + .7, min(s + 1.9, dur), 0, .08, "harpoon", fade=.1)
        m.play("harpoon_home", s + 1.9, 0, .02, "harpoon")


def octopus(m, dur):
    for s in _groups(m, 1.3, dur, .5):
        for b in range(2): m.play("octopus_swat", s + .16 * b, m.r.uniform(-.7, .7), .10, "octopus")
        if m.r.random() < .1: m.play("octopus_bored", s + .7, 0, .02, "octopus")


def ufo(m, dur):
    for s in _groups(m, 2.8, dur, .5):
        m.play("ufo_fire", s, 0, .02, "UFO")
        m.loop("ufo_hover_loop", s + .5, min(s + 2.6, dur), .3, .12, "UFO", fade=.15)
        for b in range(2):
            m.play("ufo_grab", s + .7 + .14 * b, m.r.uniform(-.6, .6), .12, "UFO")
            m.play("ufo_drop", s + 1.9 + .16 * b, m.r.uniform(-.6, .6), .12, "UFO")


def drain(m, dur):
    for s in _groups(m, 8, dur, 1.0):
        m.play("drain_open", s, .3, .12, "drain")
        m.loop("drain_loop", s + .3, min(s + 4.1, dur), .3, .12, "drain")
        m.play("drain_close", s + 4.0, .3, .12, "drain")


def gulls(m, dur):
    for s in _groups(m, 1.1, dur, .4):
        m.play("gull_toss", s, 0, .02, "seagulls")
        for b in range(4): m.play("gull_dive", s + .4 + m.r.uniform(0, .5), m.r.uniform(-.7, .7), m.r.uniform(.05, .2), "seagulls")
        if m.r.random() < .12: m.play("gull_squabble", s + .8, .4, .15, "seagulls")


def crabs(m, dur):
    m.loop("crab_run_loop", 1, dur - 1, 0, .08, "crab crew")
    for s in _groups(m, 1.3, dur, .4):
        m.play("crab_out", s, 0, .02, "crab crew")
        for b in range(5): m.play("crab_pinch", s + .5 + m.r.uniform(0, .6), m.r.uniform(-.6, .6), m.r.uniform(.03, .15), "crab crew")
        if m.r.random() < .4: m.play("crab_king", s + .9, .2, .08, "crab crew")


def sharknado(m, dur):
    m.play("sharknado_start", .5, .2, .08, "sharknado")
    m.loop("sharknado_loop", 1.5, dur - 2, .1, .08, "sharknado")
    m.play("sharknado_end", dur - 2.2, .2, .08, "sharknado")


def shower(m, dur):
    for s in _groups(m, 2.2, dur, .5):
        m.play("shower_fire", s, 0, .02, "meteor shower")
        for b in range(5):
            p, f = m.r.uniform(-.8, .8), m.r.uniform(.12, .4)
            m.play("shower_fall", s + .55 + .17 * b, p, f, "meteor shower")
            m.play("shower_land", s + 1.4 + .17 * b, p, f, "meteor shower")


def fire_tornado(m, dur):
    m.play("fire_tornado_start", .5, .2, .08, "fire tornado")
    m.loop("fire_tornado_loop", 1.5, dur - 2, -.1, .08, "fire tornado")
    m.play("fire_tornado_end", dur - 2.2, .2, .08, "fire tornado")


def nuke(m, dur):
    for s in _groups(m, 2.0, dur, .5):
        m.play("nuke_tub", s, 0, .02, "nuclear ducks")
        for b in range(6):
            p, f, at = m.r.uniform(-.8, .8), m.r.uniform(.08, .35), s + 1.0 + .25 * b
            m.play("nuke_fuse", at, p, f, "nuclear ducks")
            m.play("nuke_boom", at + 1.33, p, f, "nuclear ducks")


def flamingo(m, dur):
    for s in _groups(m, .5, dur, .3):
        for b in range(2): m.play("flamingo_peck", s + .12 * b, m.r.uniform(-.4, .4), .04, "inflatable flamingo")
        if m.r.random() < .16: m.play("flamingo_pump", s + .3, 0, .02, "inflatable flamingo")


def saws(m, dur):
    m.loop("saw_loop", 1, dur - 1, 0, .02, "saw wheels")
    for s in _groups(m, .35, dur, 1.2): m.play("saw_hit", s, m.r.uniform(-.3, .3), .05, "saw wheels")


def frost(m, dur):
    for s in _groups(m, 1.05, dur, .4):
        m.play("frost_sneeze", s, 0, .04, "frost exhaust")
        if m.r.random() < .7: m.play("frost_break", s + 1.4, m.r.uniform(-.5, .5), .10, "frost exhaust")


def laser(m, dur):
    m.loop("laser_loop", 1, dur - 1, 0, .04, "laser headlights")
    for s in _groups(m, .45, dur, 1.2): m.play("laser_burn", s, m.r.uniform(-.4, .4), .12, "laser headlights")


def slick(m, dur):
    m.loop("slick_loop", 1, dur - 1, 0, .04, "sunscreen slick")
    for s in _groups(m, .9, dur, 1.4):
        for b in range(2): m.play("slick_slip", s + m.r.uniform(0, .5), m.r.uniform(-.6, .6), .12, "sunscreen slick")


def lightning_link(m, dur):
    m.loop("link_loop", 1, dur - 1, .2, .08, "lightning link")
    for s in _groups(m, .55, dur, 1.2):
        for b in range(2): m.play("link_zap", s + .11 * b, m.r.uniform(-.6, .6), .12, "lightning link")
        if m.r.random() < .1: m.play("link_cat", s + .3, 0, .03, "lightning link")


def ghosts(m, dur):
    m.loop("ghost_loop", 1, dur - 1, -.2, .10, "ghost cars")
    for s in _groups(m, .75, dur, 1.2):
        for b in range(2): m.play("ghost_boo", s + .22 * b, m.r.uniform(-.6, .6), .10, "ghost cars")


def babies(m, dur):
    for s in _groups(m, 1.4, dur, .5):
        for b in range(2): m.play("baby_fire", s + .4 * b, m.r.uniform(-.2, .2), .03, "roof tower")
        if m.r.random() < .15: m.play("baby_babble", s + .9, 0, .03, "roof tower")


def kraken(m, dur):
    for s in _groups(m, 1.0, dur, .5):
        for b in range(3): m.play("kraken_dog", s + .16 * b, m.r.uniform(-.7, .7), m.r.uniform(.08, .25), "kraken")


def dance(m, dur):
    m.loop("dance_loop", 1.5, dur - 1.5, .1, .05, "dance floor", fade=.05)
    for s in np.arange(1.0, dur - 3, 3.0): m.play("dance_drop", s, .1, .05, "dance floor")


def abduction(m, dur):
    for s in _groups(m, 5.0, dur, .3):
        m.play("mother_call", s, 0, .02, "alien abduction")
        for b in range(2):
            a, p, f = s + .8 + .5 * b, (-.5, .5)[b], (.10, .22)[b]
            m.play("mother_arrive", a, p, f, "alien abduction")
            m.loop("mother_vacuum_loop", a + 1.1, min(a + 5.0, dur), p, f, "alien abduction", (1, 1.06)[b], .15)
            for k in range(18): m.play("mother_slurp", a + 1.6 + .2 * k, p, f, "alien abduction")
            m.play("mother_leave", a + 5.0, p, f, "alien abduction")


def ballet(m, dur):
    m.loop("ballet_loop", 1.5, dur - 1, 0, 0, "flamingo blender")
    m.loop("ballet_saws_loop", 1.5, dur - 1, 0, .03, "flamingo blender")
    for s in _groups(m, .35, dur, 1.6):
        m.play("ballet_hit", s, m.r.uniform(-.6, .6), m.r.uniform(.05, .15), "flamingo blender")
        if m.r.random() < .06: m.play("ballet_leap", s, m.r.uniform(-.6, .6), .06, "flamingo blender")


def army(m, dur):
    m.loop("army_march_loop", 1, dur - 1, -.2, .08, "ghost army")
    for s in _groups(m, .6, dur, .8): m.play("army_boohoo", s, m.r.uniform(-.4, .4), .08, "ghost army")


def storm(m, dur):
    m.loop("storm_loop", 1, dur - 1, 0, 0, "storm grid")
    for s in _groups(m, .4, dur, 1.2): m.play("storm_zap", s, m.r.uniform(-.7, .7), m.r.uniform(.08, .25), "storm grid")
    for s in _groups(m, 2.4, dur, 1.5): m.play("storm_pounce", s, m.r.uniform(-.4, .4), .08, "storm grid")


def bombers(m, dur):
    m.loop("bomber_fly_loop", 1, dur - 1, -.4, .10, "crab bombers")
    m.loop("bomber_fly_loop", 1.4, dur - 1, .5, .20, "crab bombers", 1.09)
    for s in _groups(m, 1.5, dur, .4):
        m.play("bomber_launch", s, 0, .02, "crab bombers")
        for b in range(6):
            a, p, f = s + .5 + .16 * b, m.r.uniform(-.7, .7), m.r.uniform(.08, .28)
            m.play("bomber_drop", a, p, f, "crab bombers")
            m.play("bomber_land", a + 1.2, p, f, "crab bombers")
            m.play("bomber_kart", a + 2.3, p, f, "crab bombers")
        if m.r.random() < .3: m.play("bomber_tips", s + .9, 0, .02, "crab bombers")


def bobrun(m, dur):
    m.loop("slide_bob_loop", 1.2, dur - 1, .3, .08, "slip and slide")
    m.loop("slide_bob_loop", 2.0, dur - 1, -.4, .18, "slip and slide", 1.1)
    for s in _groups(m, .8, dur, .4):
        m.play("slide_freeze", s, 0, .03, "slip and slide")
        for b in range(2): m.play("slide_spin", s + m.r.uniform(.1, .6), m.r.uniform(-.6, .6), .12, "slip and slide")
    for s in _groups(m, 2.4, dur, 1.0):
        m.play("slide_bob_start", s, .2, .06, "slip and slide")
        m.play(("slide_bob_jump", "slide_bob_crash")[int(m.r.integers(2))], s + 1.6, m.r.uniform(-.5, .5), .12, "slip and slide")
    for s in _groups(m, 6.0, dur, 2.5): m.play(("slide_score", "slide_judge_sneeze")[int(m.r.integers(2))], s, 0, .02, "slip and slide")


def _evolved(loops=(), often=(), rare=()):
    """A mini evolution. loops: names. often, rare: (name, every how many seconds, how many at once)."""
    def play(m, dur):
        fam = play.family
        for n in loops: m.loop(n, 1, dur - 1, m.r.uniform(-.4, .4), .08, fam)
        for n, every, count in (*often, *rare):
            for s in _groups(m, every, dur, .6 + .3 * every):
                for b in range(count): m.play(n, s + .13 * b, m.r.uniform(-.6, .6), m.r.uniform(.04, .16), fam)
    return play


EVOLVED = {
    "dinosaur boots": _evolved(often=[("boots_step", .6, 1)], rare=[("boots_drop", 6, 1), ("boots_leave", 6, 1)]),
    "angry palm": _evolved(often=[("palm_throw", .9, 2)], rare=[("palm_grow", 2.9, 2), ("palm_leave", 5, 1), ("palm_grumble", 4, 1)]),
    "joyride": _evolved(["joyride_loop"], [("joyride_scoop", 2.4, 1), ("joyride_tip", 3.4, 1)]),
    "walkabout": _evolved(["walkabout_loop"], [("walkabout_gulp", 2.2, 1)], [("walkabout_rise", 8, 1), ("walkabout_leave", 8, 1)]),
    "finders keepers": _evolved(often=[("thief_grab", 1.1, 3), ("thief_victim", 1.3, 1)], rare=[("thief_drop", 2, 1), ("thief_board", 2, 1)]),
    "wobbly tower": _evolved(["wobbly_loop"], rare=[("wobbly_build", 6, 1), ("wobbly_snap", 2.5, 1), ("wobbly_fall", 6, 1)]),
    "frying pan": _evolved(["pan_sizzle_loop"], rare=[("pan_closes", 7, 1), ("pan_butter_drop", 7, 1), ("pan_butter_melt", 7, 1)]),
    "walkies": _evolved(["fluffy_loop"], [("fluffy_lead", 1.1, 1), ("fluffy_bark", 2.2, 1)], [("fluffy_appear", 9, 1), ("fluffy_shake", 9, 1)]),
    "sticky ball": _evolved(["sticky_loop"], [("sticky_stick", .4, 1)], [("sticky_full", 5, 1), ("sticky_burst", 5, 1)]),
    "dizzy board": _evolved(["dizzy_loop"], [("dizzy_blown", .7, 2)], [("dizzy_unfold", 2.4, 1), ("dizzy_sick", 2.4, 1)])}
EVOLVED.update({
    "gulp": _evolved(often=[("gulp_swallow", 1.1, 2)], rare=[("gulp_burp", 6, 1)]),
    "loose screws": _evolved(["loose_roll_loop", "saw_loop"], [("saw_hit", .4, 1)], [("loose_let_go", 3, 2), ("loose_turn", 3, 2), ("loose_clip_on", 3, 2)]),
    "conga line": _evolved(["conga_loop"], rare=[("conga_ends", 9, 1)]),
    "wall of sound": _evolved(often=[("wall_beat", .75, 1), ("wall_hop", .75, 2)], rare=[("wall_rises", 7, 2), ("wall_sinks", 7, 2)]),
    "nest egg": _evolved(["duck_march_loop"], [("egg_drops", 1.6, 2), ("egg_hatches", 1.6, 2), ("duck_boom", 1.0, 2)], [("egg_sergeant", 3.3, 1)]),
    "bubble wrap": _evolved(often=[("wrap_hit", 1.2, 1), ("bubble_blow", 2.1, 1)], rare=[("wrap_grows", 9, 1), ("wrap_bursts", 9, 1)])})
for _n, _f in EVOLVED.items(): _f.family = _n


WEAPONS = {"personal wave": personal_wave, "shark pack": shark_pack, "beach ball": beach_ball, "coconut mortar": coconut_mortar,
           "duck army": duck_army, "boomerang": boomerang, "whale": whale, "tornado": tornado, "bubble blower": bubbles_,
           "meteor landing": meteor, "fire trail": fire, "loud speakers": speakers, "disco ball": disco, "harpoon": harpoon, "octopus": octopus,
           "UFO": ufo, "drain": drain, "seagulls": gulls, "crab crew": crabs,
           "inflatable flamingo": flamingo, "saw wheels": saws, "frost exhaust": frost, "laser headlights": laser, "sunscreen slick": slick,
           "lightning link": lightning_link, "ghost cars": ghosts, "roof tower": babies}
NEW = ("inflatable flamingo", "saw wheels", "frost exhaust", "laser headlights", "sunscreen slick", "lightning link", "ghost cars", "roof tower")
SUPERS = {"pinball": pinball, "tsunami": tsunami, "sharknado": sharknado, "meteor shower": shower, "fire tornado": fire_tornado, "nuclear ducks": nuke, "kraken": kraken, "dance floor": dance,
          "alien abduction": abduction, "flamingo blender": ballet, "ghost army": army, "storm grid": storm, "crab bombers": bombers, "slip and slide": bobrun}
WEAPONS.update(SUPERS)
WEAPONS.update(EVOLVED)


def background(m, dur, music=("1_groove", "2_drive", "3_tune", "4_wild")):
    """Hits, splashes, voices, crowd, engine and music: what every weapon has to be heard over."""
    for s in np.sort(m.r.uniform(0, dur - 1, int(dur * 11))):
        p, f = m.r.uniform(-.8, .8), m.r.uniform(.05, .4)
        m.play("surfer_bonk", s, p, f, "hits")
        if m.r.random() < .5: m.play("surfer_wipeout", s + .1, p, f, "hits")
        if m.r.random() < .12: m.play("surfer_voice_wipeout", s + .1, p, f, "voices")
        if m.r.random() < .3: m.play("xp_small", s + .6, 0, .05, "xp")
    n = m.n
    t = tline(dur)[:n]
    rp = .65 + .2 * np.sin(t * .7) + .1 * np.sin(t * 1.9)
    car = demo._engine(rp, rp, np.zeros(n), np.zeros(n), rp * .4, np.zeros(n), np.zeros(n), SR) * db(demo.ENGINE_DB)
    m.bus["engine"] = np.stack([car, car], axis=1)
    crowd = demo.looped("effects/crowd_big.wav", n) + demo.looped("effects/crowd_far.wav", n) + demo.looped("effects/beach_loop.wav", n)
    m.bus["crowd"] = np.stack([crowd, crowd], axis=1)
    m.bus["music"] = sum(demo.looped(f"music/music_battle_{k}.wav", n) for k in music)


EDGES = np.geomspace(60, 12000, 23)


def bands(x):
    f, _, s = signal.stft(x, SR, nperseg=2048, noverlap=1536, axis=0)
    p = (np.abs(s) ** 2).sum(axis=1) if x.ndim == 2 else np.abs(s) ** 2
    return np.stack([p[(f >= a) & (f < b)].sum(axis=0) + 1e-14 for a, b in zip(EDGES, EDGES[1:])])


def standing_out(m, fams):
    """For every start of a sound: how far its two clearest bands rise over everything else, in dB. Above 0 is audible, above 4 is clear."""
    B = {k: bands(x) for k, x in m.bus.items()}
    total = sum(B.values())
    out = {}
    for fam in fams:
        rest = total - B[fam] + 1e-14
        ratio = 10 * np.log10(B[fam] / rest)
        hop = 512 / SR
        v = []
        for at, d in m.starts.get(fam, []):
            a, b = int(at / hop), int((at + min(d, 1.2)) / hop) + 1
            w = ratio[:, a:b]
            if w.shape[1] > 1:
                v.append(np.sort(np.sort(w, axis=1)[:, -2:].mean(axis=1))[-2:].mean())     # best 20 ms of the two best bands
        out[fam] = np.array(v)
    return out


def six(names, dur=20.0, seed="six"):
    m = Fight(dur, seed + "".join(names))
    background(m, dur)
    for n in names:
        WEAPONS[n](m, dur)
    m.run()
    return m


def trial(names):
    quiet()
    m = six(names)
    s = standing_out(m, names)
    return {n: (np.percentile(s[n], 20), np.median(s[n]), integrated(m.bus[n]), len(s[n])) for n in names}, integrated(sum(m.bus.values()))


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    r = rng("combos")
    normal, supers = [n for n in WEAPONS if n not in SUPERS and n not in EVOLVED], list(SUPERS)
    names = list(WEAPONS)
    combos = [tuple(r.choice(normal, 6, replace=False)) for _ in range(9)]                       # six normal ones
    combos += [tuple(supers[k:k + 2]) + tuple(r.choice(normal, 4, replace=False)) for k in range(0, len(supers), 2)]      # two super weapons and four normal ones
    combos += [("personal wave", "UFO", "drain", "seagulls", "crab crew", "tornado"), NEW[:6], NEW[2:], ("inflatable flamingo", "saw wheels", "ghost cars", "roof tower", "kraken", "dance floor")]
    e = list(EVOLVED)                                              # six evolved ones, and evolved ones next to normal ones and super weapons
    combos += [tuple(e[:6]), tuple(e[4:10]), tuple(e[:10:2]) + ("shark pack",), tuple(e[1:10:2]) + ("storm grid",)]
    combos += [tuple(e[10:]), ("gulp", "nest egg", "wall of sound", "dizzy board", "kraken", "crab bombers"), ("loose screws", "conga line", "bubble wrap", "frying pan", "whale", "seagulls")]
    part = os.environ.get("PART")                                  # PART=0/3: only every third set, to run several at once
    want = sys.argv[1:]                                            # only sets with these
    combos = [c for c in combos if not want or any(w in n for w in want for n in c)]
    if part: combos = combos[int(part[0])::int(part[2])]
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", 2)), initializer=quiet) as p:
        res = list(p.map(trial, combos))
    print(f"{len(combos)} sets of six weapons, everything else running. dB over the rest of the mix (above 0 audible, above 4 clear)")
    print(f"{'':16}{'typical':>9}{'worst set':>11}{'weak starts':>13}{'LUFS':>8}")
    for n in names:
        v = np.array([x[0][n] for x in res if n in x[0]])
        if len(v): print(f"{n:16}{np.median(v[:, 1]):9.1f}{v[:, 1].min():11.1f}{np.median(v[:, 0]):13.1f}{np.median(v[:, 2]):8.1f}")
    print("whole mix:", " ".join(f"{x[1]:.1f}" for x in res), "LUFS")
