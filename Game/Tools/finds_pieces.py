"""The finds' art for bake_props.py and export_weapons.py: which files, which pieces, and one cut that the weapons never needed. See docs/finds.md for the lines that use this."""
import copy
import numpy as np

# For export_weapons.py. Paths start at the art folder.
FILES = {n: 'finds/' + n for n in ('golden-duck', 'wheel-of-misfortune', 'sandcastle', 'leap-of-shame', 'shopping-cart', 'gnorman')}

# For bake_props.py, written like its own list. New here:
# without / alone: leaves out what hangs on these bones, or keeps nothing else. places: a spot by another name, for bones that share theirs. tint: a colour for a white piece.
FLAGS = dict(Red='ef4236', Teal='12a7b5', Yellow='ffc21f', Green='3da34d')
PIECES = {
    'golden-duck': dict(Find_Duck=dict(root='Duck', lod=1), Find_Throne=dict(root='Throne', spots=['Cushion']), Find_Pole=dict(root='^Pole'), Find_Pole_Clamp=dict(root='^Clamp'), Find_Nest=dict(root='Nest'), Find_Pond=dict(root='Pond')),
    # The game turns the disc, so it is a piece of its own.
    'wheel-of-misfortune': dict(Find_Wheel=dict(root='Wheel', without=['Wheel'], lod=1, places=dict(Disc='Wheel')), Find_Wheel_Disc=dict(root='Wheel', alone=['Wheel'], clips=0)),
    'sandcastle': dict(Find_Hill=dict(root='Hill'), Find_Tower=dict(root='Tower'), Find_Small=dict(root='Small'), Find_Crown=dict(root='Crown'), **{'Find_Flag_' + n: dict(root='Flag', tint=c) for n, c in FLAGS.items()}),
    'leap-of-shame': dict(Find_Gull=dict(root='Gull', lod=1), Find_Jury=dict(root='Jury'), Find_Sign=dict(root='Sign'), **{f'Find_Hoop_{i}': dict(root=f'Hoop_{i}', lod=1) for i in range(1, 6)}),
    'shopping-cart': dict(Find_Lost_wheel=dict(root='Lost_wheel'), Find_Receipt=dict(root='Receipt')),
    'gnorman': dict(Find_Gnorman=dict(root='Gnorman', lod=1, spots=['Catch', 'Line'])),
}


def linear(c):
    c = np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)]) / 255
    return [*np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).round(4).tolist(), 1]


def bake_cut(bake, g, name, spec):
    """bake() of bake_props.py for all pieces, the weapons' too. Those pass through unchanged."""
    if not name.startswith('Find_'): return bake(g, name, spec)
    bones = {i for s in g.j.get('skins', []) for i in s['joints']}; top = spec['root'].lstrip('^')
    # A skeleton and one of its bones may share a name. The piece hangs on the skeleton, and a spot is always a bone.
    here = [i for i, x in enumerate(g.nodes) if x['name'] == top and i not in bones]
    if len(here) != 1: raise SystemExit(f'{name}: {len(here)} objects called {top}')
    inside = set(g.below(here[0])); named = {g.nodes[i]['name']: i for i in inside & bones}
    by, kept = dict(g.by), dict(g.kept); places = {**{s: s for s in spec.get('spots', ())}, **spec.get('places', {})}
    try:
        g.by[top] = here[0]
        for s, bone in places.items(): g.by[s] = named[bone]
        if 'without' in spec or 'alone' in spec:
            want = {named[b] for b in spec.get('alone', spec.get('without'))}; keep = 'alone' in spec
            for i in inside:
                x = g.nodes[i]
                if 'mesh' not in x or 'skin' not in x: continue
                joints = g.j['skins'][x['skin']]['joints']
                for p in g.j['meshes'][x['mesh']]['primitives']:
                    # Every part is rigid, so the strongest bone of a corner speaks for its whole triangle.
                    j, w = g.get(p['attributes']['JOINTS_0']).astype(int), g.get(p['attributes']['WEIGHTS_0'])
                    on = np.isin(np.array(joints)[np.take_along_axis(j, w.argmax(1)[:, None], 1)[:, 0]], list(want))
                    t = g.get(p['indices']).reshape(-1, 3).astype(int); t = t[on[t[:, 0]] == keep]
                    g.kept[p['indices']] = t.reshape(-1, 1)
        out = bake(g, name, {**{k: v for k, v in spec.items() if k not in ('without', 'alone', 'places', 'tint')}, 'spots': list(places)})
    finally: g.by, g.kept = by, kept
    prims = out[0]
    for m in list(prims):
        # Corners that nobody needs any more go too.
        p = prims[m]; used, t = np.unique(np.concatenate(p['tris']).ravel(), return_inverse=True)
        if not len(used): del prims[m]; continue
        p.update(at={k: [np.concatenate(v)[used]] for k, v in p['at'].items()}, tris=[t.reshape(-1, 3)], n=len(used))
    out = (*out[:-1], float(max(np.abs(p['at']['POSITION'][0]).max() for p in prims.values())))
    if 'tint' in spec:
        for m in list(prims):
            new = m + '_' + name.rsplit('_', 1)[1]
            for x in [x for x in g.j['materials'] if slug_(x['name']) == m]: x = copy.deepcopy(x); x['name'] = new; x.setdefault('pbrMetallicRoughness', {})['baseColorFactor'] = linear(spec['tint']); g.j['materials'].append(x)
            prims[new] = prims.pop(m)
    return out


def slug_(s):
    import bake_props
    return bake_props.slug(s)
