"""What the thieves do to a surfer: python surfers_robbed.py -> surfer-robbed.blend and .glb

Three clips on the crowd's own skeleton of 20 bones, so they fit all six looks on every map. Needs no new surfer.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE)
ART = os.path.normpath(os.path.join(HOME, '..', '..'))
sys.argv = ['x']                                       # or the poses below would start their own job
__file__ = os.path.join(ART, 'more-weapons', 'source', 'surfers.py')
exec(open(__file__, encoding='utf8').read())


def legs(a, reach=.80, kick=.80):
    """One step of each foot per turn of a."""
    s, c = sin(a), cos(a); up = lambda q: max(0, q)
    return dict(th=((-.14, -reach * s - .12, -.78), (.14, reach * s - .12, -.78)),
                ca=((-.05, .16 + kick * up(c), -.95 + .45 * up(c)), (.05, .16 + kick * up(-c), -.95 + .45 * up(-c))),
                foot=((16 * up(-s) + 20 * up(c), 0, -6), (16 * up(s) + 20 * up(-c), 0, 6)))


def chase_board(arm, f):
    """Both hands up, eyes on the board. He nearly has it, every single time"""
    a = tau * (f - 1) / 12; s = sin(a); c = cos(a)
    pose(arm, (15, 3 * s, 9 * s), (0, 0, 0), (-3, 0, -9 * s), (-8, 0, -8 * s), (-40, 0, 5 * s),
         ua=((-.42, -.48, .76 + .10 * c), (.56, -.42, .72 - .10 * c)), fa=((-.10 + .16 * s, -.36, .95 + .15 * c), (.34 + .16 * s, -.36, .95 - .15 * c)), **legs(a))


def chase_fist(arm, f):
    """One fist for the gull, the other arm does the running"""
    a = tau * (f - 1) / 24; b = 2 * a; s = sin(b); w = sin(4 * a)
    pose(arm, (20, 3 * s, 10 * s), (0, 0, 0), (-4, 0, -10 * s), (-8, 0, -8 * s), (-36, 5 * sin(a), 7 * sin(a)),
         ua=((-.62, -.40, .66 + .10 * w), (.45, -.55 * s + .15, -.72)), fa=((.02, -.30 - .30 * w, .98), (.10, -.80, .20 - .55 * s)), hand=((0, 0, 0), (0, 0, 0)), **legs(b, .92, .9))


def robbed(arm, f):
    """He holds on for a moment, loses, looks at his empty hand and understands"""
    t = f - 1; E = lambda *k: ease(list(k), t); fist = smoothstep(17, 19, t); shake = sin((t - 17) * 1.9) * fist; w = sin(t * 1.9) * max(0, 1 - t / 8)
    lift = smoothstep(0, 3, t) * (1 - smoothstep(7, 10, t)); kick = sin(t * 2.2) * lift
    pose(arm, (E((0, 0), (4, -10), (8, 6), (13, 2), (24, 8)), E((0, 0), (4, 12), (9, 0)) + 4 * w, E((0, 0), (12, 0), (24, 0))), (0, 0, 0),
         (E((0, 0), (10, 10), (17, 0)), 0, 0), (E((0, 0), (4, -12), (10, 12), (17, -4)), 0, E((0, 0), (12, 14), (18, 0))), (E((0, -10), (4, -42), (9, -30), (12, 26), (15, 26), (18, -36)), 0, E((0, 24), (9, 10), (12, 24), (15, 24), (18, 0))),
         ua=((-.55 - .1 * lift, -.25 - .35 * lift, E((0, -.6), (4, .7), (9, .3), (13, -.8), (17, -.4), (19, .75))), (.60, E((0, -.1), (4, -.3), (12, -.45)), E((0, -.6), (4, .95), (9, .8), (12, -.45), (17, -.3), (19, .75)))),
         fa=((-.15, -.55 + .3 * lift, E((0, .5), (4, .9), (13, -.4), (17, .3), (19, .95)) + .25 * shake), (E((0, .1), (4, .25), (12, -.25), (19, .30)), E((0, -.7), (4, -.15), (12, -.95), (19, -.45)), E((0, .2), (4, 1), (12, .25), (19, .95)) - .25 * shake)),
         th=((-.22, -.12 - .55 * kick, -.95), (.22, -.12 + .55 * kick, -.95)), ca=((-.06, .12 + .5 * lift, -.96), (.06, .12 + .5 * lift, -.96)), foot=((30 * lift, 0, -10), (30 * lift, 0, 10)))


CLIPS = {'Surfer_Robbed': (25, robbed, 1), 'Surfer_ChaseBoard': (13, chase_board, 1), 'Surfer_ChaseFist': (25, chase_fist, 1)}
GROUND.update({'Surfer_Robbed': lambda f: .30 * smoothstep(1, 4, f) * (1 - smoothstep(7, 10, f)) + .07 * abs(sin((f - 18) * 1.0)) * smoothstep(17, 19, f) * (1 - smoothstep(22, 24, f)),
               'Surfer_ChaseBoard': lambda f: .10 * abs(cos(tau * (f - 1) / 12)), 'Surfer_ChaseFist': lambda f: .10 * abs(cos(2 * tau * (f - 1) / 24))})

if __name__ == '__main__':
    arm = library(); s = bpy.context.scene; s.render.fps = 24
    for name, (n, fn, step) in CLIPS.items():
        if arm.animation_data:
            for t in arm.animation_data.nla_tracks: t.mute = True      # or an earlier clip leaks into the first frame
        s.frame_set(1); clip(arm, name, n, lambda f: grounded(arm, fn, name, f), step); linear(name)
    rest(arm); play('Surfer_ChaseBoard')
    for a in bpy.data.actions: a.use_fake_user = True
    bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all(); t = {'__name__': 'tidy', '__file__': 'x'}
    exec(open(os.path.join(ART, 'super-weapons', 'source', 'tidy.py'), encoding='utf8').read(), t); t['tidy_save'](os.path.join(HOME, 'surfer-robbed.blend'))
    for t in arm.animation_data.nla_tracks: t.mute = False
    for o in bpy.data.objects: o.select_set(o == arm or o.parent == arm)
    bpy.ops.export_scene.gltf(filepath=os.path.join(HOME, 'surfer-robbed.glb'), export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='JPEG')
    print('OUT saved surfers')
