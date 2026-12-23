"""Surfer_Sizzle: what a surfer does in the pan. python run.py surfers -> surfer-sizzle.blend, on the shared skeleton of 20 bones, like surfer-actions of more-weapons"""
import math

text = open(MORE + '/surfers.py', encoding='utf8').read(); text = text[text.index('def world_turn'):text.index("if ARGS and ARGS[0]=='save'")]
exec(text)


def height(t):
    """How far his seat is above the pan. He sits, notices, and is up in the air for most of the second"""
    return 0 if t < 5 or t >= 21 else 1.15 * (1 - ((t - 13) / 8) ** 2)


def sizzle(arm, f):
    t = (f - 1) % 24; h = height(t) / 1.15; sit = 1 - smoothstep(3, 6, t) + smoothstep(19.5, 23, t); sq = ease([(0, 1), (2.5, .5), (5, 0), (20.5, 0), (22.5, 1.2), (24, 1)], t); k = sin(t * 1.55) * (1 - sit); hold = ease([(0, 0), (4, 0), (8, 1), (18, 1), (22, 0), (24, 0)], t)
    mix = lambda a, b, u: tuple(x + (y - x) * u for x, y in zip(a, b))
    pose(arm, (-14 * sit + 15 * hold, 6 * k, 8 * sin(tau * t / 24)), (0, 0, 0), (10 * sit + 8 * hold, 0, 0), (6 * sit + 6 * hold, 0, 7 * k), (-18 * hold + 10 * sq * sit, 8 * k, 6 * k),
         ua=(mix((-.80, .12, -.12 + .5 * (1 - sit)), (-.62, .42, -.66), hold), mix((.80, .12, -.12 + .5 * (1 - sit)), (.62, .42, -.66), hold)), fa=(mix((-.62, -.2, -.30 + .9 * (1 - sit)), (.34, .62, -.62), hold), mix((.62, -.2, -.30 + .9 * (1 - sit)), (-.34, .62, -.62), hold)),
         th=(mix((-.30, -.55 * k - .30, -.75), (-.42, -.88, .22), sit), mix((.30, .55 * k - .30, -.75), (.42, -.88, .22), sit)), ca=(mix((-.12, .55 + .3 * k, -.60), (-.16, -.72, .10), sit), mix((.12, .55 - .3 * k, -.60), (.16, -.72, .10), sit)), foot=((-34 * sit + 22 * (1 - sit), 0, -12), (-34 * sit + 22 * (1 - sit), 0, 12)))


CLIPS = {'Surfer_Sizzle': (25, sizzle, 1)}; GROUND = {'Surfer_Sizzle': lambda f: height((f - 1) % 24)}; FILE = 'surfer-sizzle'; FREE = (); PRE = 'surf'
ARGS = ['save']; save(); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
bpy.ops.file.pack_all(); tidy = {'__name__': 'tidy', '__file__': 'x'}; exec(open(SUPER + '/tidy.py', encoding='utf8').read(), tidy); tidy['tidy_save'](ROOT + '/%s.blend' % FILE); print('OUT saved', FILE, [o.name for o in bpy.data.objects])
