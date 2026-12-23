"""The crowd's own clips for two people in one shirt. Needs rig.py. Also works for any clip somebody makes later: refit('Name', 'file.blend') writes Name_L and Name_R.
As long as they stay upright, both do the same side by side. When a clip throws a surfer over sideways or spins him, the pair turns as ONE wide thing around its middle, otherwise the shirt would be wrung out like a towel."""
SOURCES = (('surfers/crowd/surfer-crowd.blend', None), ('more-weapons/surfer-actions.blend', 'Surfer_'), ('super-weapons/surfer-super.blend', 'Surfer_'), ('last-weapons/surfer-last.blend', 'Surfer_'))


def pair_up(D):
    """One surfer's pose becomes two."""
    x = V((1, 0, 0)); q = (D['pelvis'].to_3x3().normalized() @ x).normalized(); a = x.angle(q); w = smoothstep(radians(20), radians(50), a)
    way = x if w <= 0 else q if w >= 1 else (x * sin((1 - w) * a) + q * sin(w * a)) / sin(a)
    L = moved(D, (way - x) * HALF); R = moved(D, (x - way) * HALF); up = max(0, lowest(D) - min(lowest(L), lowest(R)))
    return shared(moved(L, (0, 0, up)), moved(R, (0, 0, up)))


def refit(name, file=None):
    P = [pair_up(D) for D in crowd_clip(name, file)]; write(name + '_L', [l for l, _ in P]); write(name + '_R', [r for _, r in P]); CLIPS.pop(name); return len(P)


def refit_all():
    done = {}
    for file, start_ in SOURCES:
        path = ART + '/' + file
        if not start_: names = [a.name for a in bpy.data.actions if not a.name.endswith(('_L', '_R'))]          # this file is open already
        else:
            with bpy.data.libraries.load(path) as (a, b): names = [n for n in a.actions if n.startswith(start_)]
        for n in names: done[n] = refit(n, path)
    return done
