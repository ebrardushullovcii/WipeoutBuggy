"""Reads roads, tower squares and loot spots out of a map's Blender file. Only the markers are loaded, so it's quick.
Use: blender -b --factory-startup -P sim/read-map.py -- <map.blend> <markers.json>, then node sim/import-map.mjs <markers.json>"""
import bpy, json, re, sys
source, target = sys.argv[sys.argv.index('--') + 1:]
wanted = re.compile(r'(SurferPath|TowerSquare|Loot)_\d+$|Tank$')
with bpy.data.libraries.load(source, link=True) as (have, take):
    take.objects = [n for n in have.objects if wanted.match(n)]
found = {o.name: o for o in take.objects if o}
def rows(kind): return [found[n] for n in sorted(found) if n.startswith(kind)]
for o in found.values(): assert o.parent is None, o.name + ' has a parent, so its location is not its world position'
json.dump(dict(
    tank=list(found['Tank'].location),
    roads=[dict(name=o.get('display_name', o.name), length=o.get('length_m'), points=[list(o.matrix_basis @ p.co.to_3d()) for p in o.data.splines[0].points]) for o in rows('SurferPath')],
    squares=[dict(x=o.location.x, y=o.location.y, group=int(o['group']), route=int(o['route']), dry=int(o.get('dry_from_wave', 1))) for o in rows('TowerSquare')],
    loot=[dict(name=o.get('display_name', o.name), x=o.location.x, y=o.location.y) for o in rows('Loot')]), open(target, 'w'))
print('found', len(rows('SurferPath')), 'roads,', len(rows('TowerSquare')), 'squares,', len(rows('Loot')), 'loot spots')
