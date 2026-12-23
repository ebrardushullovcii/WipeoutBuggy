"""The firs' clips, frame by frame at 30 a second. In every walking clip the fir stays on the spot and the game moves it: Fir_Sneak 3.4 m and Fir_Run 5 m per loop."""
from base import *
from fir import body, leg, arm, look

w = lambda x: sin(tau * x)
def step(t, n_ground, way, high):
    """One foot through a loop, t from 0 to 1: on the ground it goes back exactly as fast as the fir goes forward. Returns y, z, and how far through the air."""
    t %= 1; reach = way * n_ground / 2
    if t < n_ground: return -reach + way * t, 0., -1 + 0 * t
    q = (t - n_ground) / (1 - n_ground); return reach - 2 * reach * ease(q), high * sin(pi * q) ** .8, q
OPEN, WIDE_ = .80, 1.
SHY = (.75, 1, .30)


def make(rig):
    def sneak(f):
        t = (f - 1) / SNEAK; bob = .10 * cos(2 * tau * t); H = body(rig, .55 + bob, .16 * w(t + .05), .05, 13 + 2 * w(2 * t), 5 * w(t + .05), 0, 8 + 5 * w(2 * t + .15), 16 + 9 * w(2 * t + .3), -5 * w(t), -9 * w(t - .1))
        for s, o in (('L', 0.), ('R', .5)): y, z, q = step(t + o, .60, SNEAK_WAY, .85); leg(rig, H, s, y - .1, z, 38 if q < 0 else 38 - 60 * sin(pi * q), .05)
        for s, o in (('L', 0.), ('R', .5)): a = w(t + o + .3); arm(rig, s, 28 + 14 * a, 62, 48 - 10 * a, 20)
        look(rig, .88, 24 * w(t), -6, -10, .02, SHY)
    clip(rig, 'Fir_Sneak', SNEAK + 1, sneak, 1)

    def statue(rig, sway_, lids, x=0., one=None, k=1.):
        """One foot in the air, arms out like branches, holding its breath."""
        H = body(rig, -.05 * k, -.30 * k, 0, 2 * sway_, 5 * k + 5 * sway_, 0, -1.5 * sway_, -3 * sway_, -5 * sway_ - 3 * k, -8 * sway_ - 2 * k); leg(rig, H, 'R', 0, 0, 0, -.22 * k); leg(rig, H, 'L', -.75 * k, 1.15 * k, -18 * k, .05)
        for s, j in (('L', 1), ('R', -1)): arm(rig, s, -14 + 9 * sway_ * j, 8, -10 - 6 * sway_ * j, 0)
        look(rig, lids, x, 0, 14, .10, (.7, 1, .16), one)
    def freeze(f):
        g = clamp((f - 1) / 5); s = exp(-(f - 1) / 9) * sin((f - 1) * .95) * 2.2 * (f > 1)
        lids = keys(f, ((1, .88), (4, 1.05), (19, 1.05), (22, 0.))); x = keys(f, ((7, 0), (10, -26), (13, -26), (16, 24), (18, 24), (20, 0))); statue(rig, s * (1 - clamp((f - 26) / 5)), lids, x, None, ease(.4 + .6 * g))
    clip(rig, 'Fir_Freeze', 31, freeze, 1)
    def frozen(f):
        t = (f - 1) / 60; p = keys(f, ((22, 0.), (27, .52), (43, .52), (47, 0.))); x = keys(f, ((27, 0), (31, -22), (35, -22), (39, 20), (43, 20), (47, 0))); statue(rig, .55 * w(2 * t) * 1. + .25 * w(5 * t) * ease(clamp(t * 6)) * ease(clamp((1 - t) * 6)), 0., x, p)
    clip(rig, 'Fir_Frozen', 61, frozen, 1)

    def run(f, k=1.):
        t = (f - 1) / RUN; H = body(rig, .30 + .22 * cos(2 * tau * t + .6), 0, 0, 14, 6 * w(t), 8 * w(t + .1), -14 + 12 * w(2 * t + .1), -26 + 20 * w(2 * t - .1), 8 * w(t - .1), 14 * w(t - .2))
        for s, o in (('L', 0.), ('R', .5)): y, z, q = step(t + o, .36, RUN_WAY, 1.15); leg(rig, H, s, y, z + (.18 * sin(pi * min(1, max(0, q) * 1)) if q > 0 else 0), 20 if q < 0 else 20 + 45 * sin(pi * min(1, q * 1.4)) * (q < .7) - 15 * (q > .7) * sin(pi * (q - .7) / .3), .04)
        for s, o in (('L', 0.), ('R', .5)): arm(rig, s, 66 + 20 * w(2 * t + o), 20 + 24 * w(t + o), 22 * w(2 * t + o + .25), 0)
        look(rig, 1.05, 10 * w(t), 6, 24, .22, (1.05, 1, 1.05 + .2 * w(2 * t)))
    clip(rig, 'Fir_Run', RUN + 1, run, 1)
    def panic(f):
        """Eyes open, up in the air, and away."""
        up = 1.35 * sin(pi * clamp((f - 5) / 8)); dip = .55 * ease((f - 1) / 3) * (1 - ease((f - 4) / 2)) + .45 * ease((f - 12) / 2); H = body(rig, dip - up, 0, 0, -4 + 14 * ease((f - 10) / 5), 0, 0, -14 * sin(pi * clamp((f - 3) / 10)), 24 * cos(f * .7) * clamp((f - 2) / 3)); air = clamp(up * 1.6)
        for s, k in (('L', 1), ('R', -1)): leg(rig, H, s, .25 * k * air, max(0, up - .25 + .2 * k * air), 25 * air, .30 * air); g = ease((f - 1) / 5); arm(rig, s, -14 + 88 * g + 8 * sin(f * 2.2 + k), 8, -10 + 34 * g, 0)
        look(rig, keys(f, ((1, 0), (4, 1.12))), 0, 4, 26, .30 * clamp(f / 4), (1.15, 1, keys(f, ((1, .16), (5, 1.35)))))
    clip(rig, 'Fir_Panic', 15, panic, 1)

    def plant(f):
        """One hop, and there have never been any legs."""
        up = 1.1 * sin(pi * clamp((f - 4) / 9)); down = LIFT * ease((f - 8) / 5); land = exp(-max(0, f - 13) / 5) * sin(max(0, f - 13) * .85); gone = clamp((f - 9) / 3); H = body(rig, down - up + .10 * land, 0, 0, 14 * (1 - ease((f - 1) / 5)), 3 * land, 0, 7 * land, 16 * land, 3 * land, 0)
        for s, k in (('L', 1), ('R', -1)):
            leg(rig, H, s, 0, max(0., up - down * .4), 20 * clamp(up), .1, max(.001, 1 - gone)); g = ease((f - 5) / 8); arm(rig, s, 66 - 138 * g, 20 + 20 * g, -14 * g, 0)
            if gone > 0: move(rig, 'arm.' + s, turn=(('Y', -k * (66 - 138 * g)), ('Z', -k * (20 + 20 * g))), size=max(.001, 1 - .999 * ease((f - 9) / 5)))
        move(rig, 'trunk', size=max(.001, ease((f - 10) / 3))); move(rig, 'shorts', size=max(.001, 1 - gone)); look(rig, keys(f, ((1, 1.05), (12, 1.05), (17, 1.05), (20, 0.))), keys(f, ((13, 0), (14, -20), (16, 20), (18, 0))), 0, 14 * (1 - ease((f - 18) / 4)), .1, (.6, 1, .25)); hide(rig, ease((f - 19) / 5))
    def hide(rig, k):
        """The face goes back between the branches."""
        for s in 'LR': [setattr(rig.pose.bones[n + s], 'location', rig.pose.bones[n + s].location + rig.pose.bones[n + s].bone.matrix_local.to_3x3().transposed() @ V((0, 1.15 * k, 0))) for n in ('eye.', 'lid.', 'brow.')]
        move(rig, 'mouth', size=max(.001, .5 * (1 - k)))
    clip(rig, 'Fir_Plant', 31, plant, 1)
    def peek(f):
        t = (f - 1) / 90; H = body(rig, LIFT, 0, 0, .8 * w(t), .8 * w(t + .2), 0, 1.2 * w(t), 2.0 * w(t - .1)); 
        for s in 'LR': leg(rig, H, s, 0, 0, 0, 0, .001); move(rig, 'arm.' + s, size=.001)
        move(rig, 'trunk', size=1); move(rig, 'shorts', size=.001); look(rig, keys(f, ((20, 0.), (27, .55), (62, .55), (65, 0.))), keys(f, ((28, 0), (33, -28), (42, -28), (47, 28), (56, 28), (60, 0))), 0, 0, 0, (.6, 1, .25)); hide(rig, 1 - keys(f, ((16, 0.), (24, 1.), (66, 1.), (74, 0.))))
    clip(rig, 'Fir_Peek', 91, peek, 2)
