"""Road and floor drawn by the material instead of by the paint, for races with "floor" in Tools/races. build_race.py runs this with its own names in scope.

Painted squares smear into each other as soon as Unreal thins a piece out, and the floor below comes through the road. So all pieces with the paint 'Ship floor' share one material, and it works the colours out from two UV layers:
Way with metres across and along the road, Edge with metres outside the kerb, see art/race-ship/look/place.py. The numbers and colours come from the race's file."""


def make_ship_floor():
    # The paint goes into the file with 2.2, and every painted material raises it by dye_gamma again. So these colours look like painted ones.
    look = SETTINGS['floor']; gamma = 2.2 * SETTINGS['look']['dye_gamma']; rooms = look['rooms']
    tone = lambda h: 'float3(%s)' % ', '.join('%.4f' % ((int(h[i:i + 2], 16) / 255) ** gamma) for i in (0, 2, 4))
    many = lambda kind, name, v: f'static const {kind} {name}[{len(v)}] = {{ {", ".join(v)} }};'
    head = [many('float', 'ToRoom', ['%.2f' % r['to'] for r in rooms[:-1]]), many('float3', 'RoadOf', [tone(r['road']) for r in rooms]), many('float3', 'FloorOf', [tone(r['floor']) for r in rooms]),
            many('float4', 'LookOf', ['float4(%.2f, %.2f, %.2f, %d)' % (r.get('plank', 0), r.get('tile', 0), r.get('rough', .7), not r.get('ashore')) for r in rooms]),
            many('float', 'Kicks', ['%.2f' % v for v in look['kicks']]), many('float4', 'CutAt', ['float4(%.4f, %.4f, %.6f, %.6f)' % tuple(c[:4]) for c in look['cuts']]), many('float', 'CutLong', ['%.3f' % c[4] for c in look['cuts']]),
            *(f'static const float3 {n} = {tone(look["colours"][k])};' for n, k in (('White', 'white'), ('Kerb', 'kerb'), ('KerbAshore', 'kerb_ashore'), ('Rim', 'rim'), ('Brass', 'brass'), ('Gold', 'gold'), ('CutColour', 'shortcut'), ('Wood', 'kick')))]
    m = fresh('M_ShipFloor', LOOKS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    for k in ('used_with_nanite', 'used_with_instanced_static_meshes'): m.set_editor_property(k, True)
    n = code(g, ('ship_floor.hlsl',), dict(Pos=g.op('TruncateLWC', g.node('WorldPosition')), Way=g.node('TextureCoordinate', coordinate_index=0), Edge=g.node('TextureCoordinate', coordinate_index=1), Pattern=g.scalar('Pattern', 1)), 3, (('Rough', 1),))
    n.set_editor_property('code', '\n'.join(head) + '\n' + n.get_editor_property('code'))
    g.out((n, 'return'), 'BASE_COLOR'); g.out((n, 'Rough'), 'ROUGHNESS'); g.out(g.num(.3), 'SPECULAR')
    MEL.recompile_material(m)


def full_digits(mesh):
    """Metres along a road of two kilometres need all their digits."""
    b = SM.get_lod_build_settings(mesh, 0); b.set_editor_property('use_full_precision_u_vs', True); SM.set_lod_build_settings(mesh, 0, b)
