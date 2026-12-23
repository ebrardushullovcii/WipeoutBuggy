"""Bakes all moves and saves them next to this folder. About a minute each, and they can run side by side.

python save.py guilty       ../guilty.blend: Caught and Guilty for the five enemies with their own skeletons
python save.py carry        ../carry-off.blend: a Muscle Beach lifeguard and the crowd carrier
python save.py wrestling    ../wrestling.blend: Wrestled for the five bosses
python save.py snow-globe   ../snow-globe.blend: Shaken and Trapped for the five enemies, Souvenir for the five bosses
python save.py car-wash     ../car-wash.blend: Scrubbed for the enemies, Wash for the bosses
python save.py free-samples ../free-samples.blend: Lick, LickStuck and LickFree with the tongue, and Refuse for the bosses
python save.py numbers      ../moves.json: how long, how far apart, where he lets go

Each skeleton comes with its lightest mesh in one plain colour, just to look at. In the game the clips go on the finished characters.
"""
import json
import sys

sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from rigs import *
import carrying
import globe
import guilty
import samples
import wash
import wrestling

TOWERS = {'snow-globe': globe, 'car-wash': wash, 'free-samples': samples}

sys.path.insert(0, ART + '/super-weapons/source')
from tidy import tidy_save

COLOUR = {'tower-breaker': (.75, .12, .10), 'crowd-carrier': (.36, .16, .62), 'car-hunter': (.92, .80, .55), 'kite-surfer': (.95, .35, .55), 'small-surfer': (.95, .62, .20), 'surf-van': (.10, .62, .62),
          'board-giant': (.85, .45, .28), 'kite-captain': (.95, .75, .15), 'shark-rider': (.95, .45, .62), 'surfer-king': (.70, .06, .10), 'muscle': (.42, .24, .14), 'SurferTongue': (.90, .35, .42)}
r3 = lambda v: [round(c, 3) for c in v]


def lightest(who):
    """The same skeleton with the fewest triangles that exist."""
    f, _, _, mesh = WHO[who]
    if who == 'SurferTongue': return Rig(who)
    if '%d' not in mesh: return Rig(who, 2)
    with bpy.data.libraries.load(ART + '/' + f) as (src, _): lod = max(i for i in range(5) if mesh % i in src.objects)
    return Rig(who, lod)


def plain(r):
    m = bpy.data.materials.new('Preview_' + r.who)
    m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (*COLOUR[r.who], 1)
    m.diffuse_color = (*COLOUR[r.who], 1)
    for i, o in enumerate(r.meshes):
        o.name = r.who + '-preview' + ('-%d' % i if i else '')
        o.data.materials.clear()
        o.data.materials.append(m)
        for p in o.data.polygons: p.material_index = 0
    r.arm.name = r.who


def save(path, rigs, gap):
    for a in list(bpy.data.actions):
        if not a.name.startswith('new|'): bpy.data.actions.remove(a)
    for a in list(bpy.data.actions): a.name = a.name[4:].replace('|', '_')
    x = 0
    for r, g in zip(rigs, gap):
        plain(r)
        x += g
        r.arm.location = (x, 0, 0)
        for q in r.arm.pose.bones: q.matrix_basis = Matrix.Identity(4)
        r.use(next(a for a in bpy.data.actions if a.name.startswith(r.who)), 1)
    keep = {o for r in rigs for o in [r.arm] + r.meshes}
    for o in list(bpy.data.objects):
        if o not in keep: bpy.data.objects.remove(o)
    s = bpy.context.scene
    s.frame_start, s.frame_end = 1, max(int(a.frame_range[1]) for a in bpy.data.actions)
    bpy.data.orphans_purge(do_recursive=True)
    for i in list(bpy.data.images): bpy.data.images.remove(i)
    for a in bpy.data.actions: print('OUT', a.name, tuple(int(q) for q in a.frame_range))
    tidy_save(path)
    print('OUT', os.path.basename(path), round(os.path.getsize(path) / 1e6, 1), 'MB')


def tongue(licker, fn):
    """fn is the clip of an enemy. This is what the tongue does meanwhile."""
    def at(t):
        licker.put(fn(licker, t))
        return {'tongue_root': Matrix.Identity(4), **{n: Matrix.LocRotScale(*q) for n, q in samples.tongue(licker).items()}}
    return at


def attached(r, bone, m):
    """Something that hangs on a bone: where its origin is while the character stands in his rest pose."""
    l, q, k = m.decompose()
    return dict(bone=bone, at=r3(l), turn=[round(a * 180 / pi, 1) for a in q.to_euler()], scale=round(k.x, 3))


def make(what):
    fresh()
    if what in TOWERS:
        m = TOWERS[what]
        rigs = [lightest(w) for w in [*guilty.MOVES, *wrestling.BOSS]]
        both = [(r, m.ENEMIES if r.who in guilty.MOVES else m.BOSSES) for r in rigs]
        for r, clips in both:
            for n, (frames, fn) in clips.items(): r.clip(n, frames, lambda t: fn(r, t))
        gap = [0, 3.5, 4, 5.5, 4.5, 9, 12, 12, 12, 14]
        if what == 'free-samples':
            q = lightest('SurferTongue')
            for r, clips in both[:5]:
                for n, (frames, fn) in clips.items(): q.clip('Tongue_%s_%s' % (n, r.who), frames, tongue(r, fn))
            rigs, gap = [q] + rigs, [0, 2.5] + gap[1:]
        save('%s/%s.blend' % (HOME, what), rigs, gap)
    if what == 'guilty':
        rigs = [lightest(w) for w in guilty.MOVES]
        for r in rigs:
            for n, (frames, fn) in guilty.clips(r.who).items(): r.clip(n, frames, lambda t: fn(r, t))
        save(HOME + '/guilty.blend', rigs, (0, 3, 3.5, 5, 4))
    if what == 'carry':
        g, r = lightest('muscle'), lightest('crowd-carrier')
        for n, (frames, fn) in carrying.GUARD.items(): g.clip(n, frames, lambda t: fn(g, t))
        for n, (frames, fn) in carrying.CARRIER.items(): r.clip(n, frames, lambda t: fn(r, g, t))
        r.clip('Flying', carrying.FLYING, lambda t: carrying.carrier_flying(r, t))
        save(HOME + '/carry-off.blend', [g, r], (0, 4))
    if what == 'wrestling':
        h, rigs = Rig('hunk', 2), [lightest(w) for w in wrestling.BOSS]
        for r in rigs:
            grip = wrestling.Hunk(h, wrestling.AWAY[r.who])
            r.clip('Wrestled', wrestling.END, lambda t: wrestling.BOSS[r.who](r, grip, t))
        save(HOME + '/wrestling.blend', rigs, (0, 12, 10, 10, 13))
    if what == 'numbers':
        g = Rig('muscle', 2)
        carrying.hold_pose(g, carrying.guard_run(g, 0))
        middle = carrying.over(g) @ carrying.MIDDLE
        W = wrestling
        E = {w: Rig(w, 0) for w in [*guilty.MOVES, *W.BOSS]}
        for r in E.values(): r.put({n: Matrix.Identity(4) for n in r.J})
        json.dump(dict(
            units='metres in the lifeguard\'s own space, Blender axes: he looks to -Y, +X is his left, Z is up. Frames start at 0, 30 a second',
            guilty=dict(clips=['Caught', 'Guilty'], who=list(guilty.MOVES), frames=dict(Caught=guilty.CAUGHT, Guilty=guilty.GUILTY), loops=['Guilty']),
            carry=dict(rule='Put the crowd carrier on the lifeguard: same position, same turn, scale 1. Start both clips on the same frame. Flying is the exception: there the origin is the middle of the coat and the game throws him.',
                       pairs=[['Grab_Carrier', 'Grabbed'], ['CarryRun_Carrier', 'Carried'], ['Toss_Carrier', 'Tossed']],
                       stands_before=[0, -carrying.FAR, 0], stands_turned=180, middle_while_carried=r3(middle), release_point=r3(carrying.release(g)),
                       frames=dict(Grab_Carrier=carrying.GRAB, Grabbed=carrying.GRAB, CarryRun_Carrier=carrying.CARRY, Carried=carrying.CARRY, Toss_Carrier=carrying.TOSS, Tossed=carrying.RELEASE, Flying=carrying.FLYING),
                       grab=dict(touches=14, on_chest=23, over_head=37), toss=dict(release=carrying.RELEASE), loops=['CarryRun_Carrier', 'Carried', 'Flying']),
            wrestling=dict(rule='The boss stands this far in front of the Big Hunk, origin to origin, face to face, both at scale 1. Start Wrestled and Wrestle on the same frame.',
                           pair=['Wrestle', 'Wrestled'], away=W.AWAY, frames=dict(Wrestle=W.OVER, Wrestled=W.END), holds_from=W.GRIP, holds_until=W.LETGO, pushes_away=W.PUSH, lifeguard_done=W.OVER, end=W.END),
            attached='bone, and the place, turn (degrees, XYZ) and scale of the thing\'s own origin in the character\'s space while he stands in his rest pose. Put it there in the rest pose and let it follow the bone.',
            **{'snow-globe': dict(frames=dict(Shaken=globe.SHAKEN, Trapped=globe.TRAPPED, Souvenir=globe.SOUVENIR), loops=['Shaken', 'Trapped', 'Souvenir'],
                                  shaken='The origin is the middle of the body.', globe_scale=globe.SCALE, middle_of_body=globe.MIDDLE, souvenir_globe={w: attached(E[w], *globe.place(E[w])) for w in globe.HOLDS}),
               'car-wash': dict(frames=dict(Scrubbed=wash.SCRUBBED, Wash=wash.WASH), loops=['Scrubbed', 'Wash'], foam={w: attached(E[w], *wash.foam(E[w])) for w in wash.FOAM}),
               'free-samples': dict(frames=dict(Lick=samples.LICK, LickStuck=samples.STUCK, LickFree=samples.FREE, Refuse=samples.BOSSES['Refuse'][0]), loops=['Lick', 'LickStuck'],
                                    tongue='SurferTongue at the same place as the enemy, clip Tongue_<clip>_<enemy> on the same frame.',
                                    stands_from={w: dict(sample_cone=q[4], big_phony=q[5]) for w, q in samples.WHERE.items()})}),
            open(HOME + '/moves.json', 'w'), indent=1)
        print('OUT moves.json')


if __name__ == '__main__':
    for what in sys.argv[1:] or ['guilty', 'carry', 'wrestling', *TOWERS, 'numbers']: make(what)
