"""Writes the weapons' .blend files as GLB with every clip, without touching the art: blender -b --factory-startup -P export_weapons.py -- <art folder> <output folder> [name ...]

A file is only written again when its .blend is newer.
"""
import bpy, math, os, re, sys
import numpy as np

art, out = sys.argv[sys.argv.index('--') + 1:][:2]
only = sys.argv[sys.argv.index('--') + 3:]
FILES = {
    'weapons': 'weapons-and-items/weapons', 'items': 'weapons-and-items/items',
    **{n: 'more-weapons/' + n for n in ('tornado-drift', 'bubble-blower', 'meteor-landing', 'fire-trail', 'loud-speakers', 'disco-ball', 'harpoon-chain', 'giant-octopus', 'inflatable-flamingo', 'surfer-actions', 'breaker-actions', 'ufo', 'crab-crew', 'frost-exhaust', 'laser-headlights', 'seagull-swarm', 'black-hole-drain')},
    **{n: 'whale-drop/' + n for n in ('whale', 'whale-pool', 'squashed-surfer', 'marks', 'splash', 'whale-signal')},
    **{n: 'super-weapons/' + n for n in ('pinball', 'tsunami', 'surfer-super', 'big-one')},
    **{n: f'evolutions/{n}/{n}' for n in ('joyride', 'wobbly-tower', 'strike', 'grabby-water', 'synchronised-sharks', 'sticky-ball', 'angry-palm', 'nest-egg', 'dizzy-board', 'frying-pan', 'dinosaur-boots', 'wall-of-sound', 'walkies')},
    **{n: 'last-weapons/' + n for n in ('ghost-cars', 'lightning-link', 'roof-tower', 'sunscreen-slick')}, 'tower-babies': 'tower-babies/tower-babies', 'tower-baby-whistler': 'tower-baby-whistler/tower-baby-whistler', 'tower-baby-max': 'tower-baby-max/tower-baby-max', 'saw-wheels': 'more-weapons/saw-wheels',
    # More mini evolutions, and what they do to the surfers
    **{n: f'evolutions/{n}/{n}' for n in ('spare-sheets', 'day-out', 'static-cling', 'loose-screws')},
    **{n: f'evolutions/{n}/{n}' for n in ('gulp', 'bouncy-whale', 'bubble-wrap', 'conga-line', 'juggling-act', 'gift-wrap')}, 'surfer-gulped': 'evolutions/gulp/surfer-gulped', 'surfer-boing': 'evolutions/bouncy-whale/surfer-boing', 'surfer-wrap': 'evolutions/bubble-wrap/surfer-boing', **{n: 'evolutions/conga-line/' + n for n in ('surfer-conga', 'breaker-conga')},
    'surfer-juggled': 'evolutions/juggling-act/surfer-juggled', 'surfer-wrapped': 'evolutions/gift-wrap/surfer-wrapped', 'surfer-huddled': 'evolutions/synchronised-sharks/surfer-huddled',
    **{n: f'evolutions/{n}/{n}' for n in ('its-catching', 'hall-of-mirrors', 'finders-keepers', 'walkabout')},
    'surfer-achoo': 'evolutions/its-catching/surfer-achoo', 'surfer-mirror': 'evolutions/hall-of-mirrors/surfer-mirror', 'surfer-robbed': 'evolutions/finders-keepers/surfer-robbed',
    'effect-charms': 'effect-charms/effect-charms',
    'surfer-spare': 'evolutions/spare-sheets/surfer-spare', **{n: 'evolutions/static-cling/' + n for n in ('surfer-cling', 'breaker-cling')},
}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import finds_pieces
FILES.update(finds_pieces.FILES)
# The personal wave has its own water and is exported with the round. Race items come later.
SKIP = ('Wave_L', 'Wave_R', 'ItemBox', 'WaterBalloon', 'Banana', 'MiniWave', 'Seagull', 'Gull', 'icon')
os.makedirs(out, exist_ok=True)
# The merged weapons
FILES.update({n: 'super-weapons/' + n for n in ('sharknado', 'fire-tornado', 'kraken', 'ghost-army', 'nuclear-ducks', 'meteor-shower', 'dance-floor', 'storm-grid')})
FILES.update({n: f'super-weapons-cloud/{n}/{n}' for n in ('alien-abduction', 'crab-bombers', 'flamingo-blender', 'slip-and-slide')})
FILES.update({'grown-up': 'super-weapons-cloud/ghost-army-grown-up/grown-up', 'tough-coast': 'new-enemies/tough-coast'})
FILES.update({n: f'super-weapons-cloud/{d}/{n}' for d, n in (('slip-and-slide', 'surfer-bob'), ('flamingo-blender', 'surfer-ballet'), ('crab-bombers', 'surfer-crab'))})
# The surprises: a chest that runs away, the vacuum cleaner that brings in all XP, and what the water tank wears
FILES.update({'runaway-chest': 'finds/runaway-chest/runaway-chest', 'dustin': 'finds/dustin/dustin', 'tank-hats': 'tank-hats/tank-hats'})
# The new cars' ghosts, and what a surfer does inside a hay bale
FILES.update({'lawnmower-ghost': 'lawnmower/lawnmower-ghost', 'bumper-car-ghost': 'bumper-car/bumper-car-ghost', 'surfer-baled': 'lawnmower/surfer-baled'})
FILES.update({'swan-boat-ghost': 'swan-boat/swan-boat-ghost', 'stretch-limo-ghost': 'stretch-limo/limo-ghost', 'red-carpet': 'stretch-limo/red-carpet', 'dragster-ghost': 'dragster/dragster-ghost'})
# The ghosts of the tow truck, the ice cream truck and the shopping cart share one file
FILES['more-ghost-cars'] = 'more-ghost-cars/more-ghost-cars'
# Endless: the ice pop that bursts, and the one that stands, a suit on the surfer's own bones
FILES['ice-pop'] = 'endless/ice-pop/ice-pop'
FILES['surfer-ice-pop'] = 'endless/ice-pop/surfer-ice-pop'
# Endless: the gold crown of a tower with two long paths
FILES['gold-crown'] = 'endless/gold-crown/gold-crown'
# Tank Topps: what enemies wear and do, and the shirt that flies, the only piece his own file gives
FILES.update({'team-shirts': 'shirt-tower/team-shirts', 'shirt-roll': 'shirt-tower/shirt-tower'})
# Clamantha's sack, coupon, contract and star, and Mr. Please on his feet
FILES['bank-loose'] = 'bank-tower/bank-tower'
# Sublet's sign, pots and mound, and the three small crabs
FILES.update({'sublet-loose': 'hermit-crab-tower/hermit-crab-tower', 'flatmates': 'hermit-crab-tower/flatmates'})
# Norbert's signs, umbrella and buses
FILES['norbert-loose'] = 'signpost-tower/signpost-tower'
ONLY = {'shirt-roll': ('X_Shirt_Roll',), 'bank-loose': ('X_', 'CL_Star'), 'sublet-loose': ('HC_Post', 'P4_Pot_L', 'P4_Pot_Broken', 'M6_Mound'), 'norbert-loose': ('Sign_Ground', 'Guide_Umbrella', 'Bus')}
# The six small surprises, and what surfers do and wear in them
S = 'small-surprises/'
FILES.update({'lunch-break': S + 'lunch-break/lunch-break', 'surfer-lunch': S + 'lunch-break/lunch-break', 'gull-heist': S + 'gull-heist/gull-heist', 'mirage': S + 'mirage/mirage', 'mirage-dive': S + 'mirage/mirage-dive', 'surfer-dive': S + 'mirage/mirage-dive',
              'safety-inspection': S + 'safety-inspection/safety-inspection', 'surfer-hat': S + 'safety-inspection/safety-inspection', 'plughole-burps': S + 'plughole-burps/plughole-burps'})
LIGHT = {'surfer-lunch': ('Surfer', 'Sandwich'), 'surfer-hat': ('Surfer', 'HardHat')}  # these keep their lighter versions
ONLY.update({'lunch-break': ('LunchHorn',), 'gull-heist': ('Nest',), 'mirage': ('Mirage',), 'mirage-dive': ('DiveHeap',), 'surfer-dive': ('Surfer', 'Bones'), 'safety-inspection': ('InspectionSign', 'HatCrate'),
             'plughole-burps': ('Piano', 'Fridge', 'TelephoneBox', 'LeftBoot', 'Bathtub', 'FishingRod', 'Sofa', 'WeedyChest', 'Shadow'), **LIGHT})
if os.path.exists(os.path.join(art, 'super-weapons-cloud/crab-bombers/enemy-karts.blend')): FILES['enemy-karts'] = 'super-weapons-cloud/crab-bombers/enemy-karts'  # comes with pull request 131
if os.path.exists(os.path.join(art, 'super-weapons-cloud/flamingo-blender/smoothie.blend')): FILES['smoothie'] = 'super-weapons-cloud/flamingo-blender/smoothie'  # this one too
# What the shark rider's and the surfer king's moves show besides themselves: her fin, the sand she breaks through, the wake around her, and the wave he sends
FILES.update({**{n: 'bosses/' + n for n in ('shark-fin', 'sand-bulge', 'sand-wake')}, 'kings-wave': 'bosses/surfer-king/kings-wave'})
# What the two merged towers with Max Volume do to surfers. They come with pull request 137.
FILES.update({n: f'merged-towers/{d}/{n}' for d, n in (('go-with-the-flow', 'surfer-flow'), ('good-coach-bad-coach', 'surfer-coach')) if os.path.exists(os.path.join(art, 'merged-towers', d, n + '.blend'))})

# The three steady weapons, each with its mini evolution, and the two merges made of them
FILES.update({n: 'steady-weapons/' + n for n in ('popcorn-cannon', 'squirt-gun', 'flip-flop-launcher', 'drive-in', 'fire-brigade')})
# Big Phony's handbags, Nana's false teeth, and surfers tugging at the bag
FILES.update({'nanas-handbag': 'road-items/nanas-handbag', 'surfer-tug': 'road-items/surfer-tug'})
# What the other twelve merged towers do to ordinary surfers. Only the moves are wanted, so the foam, the tongue and the hair on end stay in the art
AT_TOWERS = {'surfer-charged': 'bad-hair-day', 'surfer-light': 'bug-zapper', 'surfer-scrubbed': 'car-wash', 'surfer-dunk': 'dunk-tank', 'surfer-jackpot': 'eel-of-fortune', 'surfer-flume': 'flume-of-doom', 'surfer-hugged': 'frankenfridge', 'surfer-lick': 'free-samples',
             'surfer-slush': 'slushie-machine', 'surfer-shaken': 'snow-globe', 'surfer-guilty': 'speed-trap', 'surfer-wacky': 'wacky-walter'}
FILES.update({n: f'merged-towers/{d}/{n}' for n, d in AT_TOWERS.items()})
ONLY.update({n: ('Kip', 'surfer') for n in AT_TOWERS})


def drive():
    """The number 9 has no clip, only the numbers in Norbert's README: half a second with one turn of the wheels, which is 4.8 m, and the body goes up and down once by 6 cm and rolls 1.5 degrees to each side."""
    bpy.context.scene.render.fps = 30; bpy.context.scene.frame_end = max(bpy.context.scene.frame_end, 16)
    for o in [o for o in bpy.data.objects if re.fullmatch(r'Bus(_Double)?_(Body|Wheel_..)', o.name)]:
        o.rotation_mode = 'XYZ'; at = o.location.copy()
        for f in range(16):
            t = 2 * math.pi * f / 15
            if 'Wheel' in o.name: o.rotation_euler.x = t
            else: o.location.z = at.z + .03 * (1 - math.cos(t)); o.rotation_euler.y = math.radians(1.5) * math.sin(t); o.keyframe_insert('location', frame=f + 1)
            o.keyframe_insert('rotation_euler', frame=f + 1)
        act = o.animation_data.action; track = o.animation_data.nla_tracks.new(); track.name = 'Drive'; track.strips.new('Drive', 1, act); o.animation_data.action = None


def bones_only():
    """A file with nothing but clips. A skeleton only gets written with something on it, so it carries one triangle that nobody bakes."""
    rig = bpy.data.objects['Surfer']; me = bpy.data.meshes.new('Bones'); me.from_pydata([(0, 0, 0), (.01, 0, 0), (0, .01, 0)], [], [(0, 1, 2)])
    o = bpy.data.objects.new('Bones', me); bpy.context.scene.collection.objects.link(o); o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig
    for b in rig.data.bones: o.vertex_groups.new(name=b.name)
    o.vertex_groups['root'].add([0, 1, 2], 1, 'REPLACE'); bpy.context.view_layer.update()


def soft_shadow():
    """The burps' shadow keeps its strength in its points, but these pieces only know pictures. So the same strengths go into one, from the middle to the edge."""
    o = bpy.data.objects['Shadow']; me = o.data; paint = me.color_attributes[0]; size = 256; half = max(v.co.length for v in me.vertices)
    rings = sorted({(round(v.co.length, 3), paint.data[v.index].color[3]) for v in me.vertices}); far = [r for r, _ in rings]; strong = [a for _, a in rings]; c = paint.data[0].color_srgb
    y, x = np.mgrid[:size, :size]; r = np.hypot(x + .5 - size / 2, y + .5 - size / 2) / (size / 2) * half; px = np.empty((size, size, 4), np.float32); px[..., :3] = c[:3]; px[..., 3] = np.interp(r, far, strong)
    img = bpy.data.images.new('T_BurpShadow', size, size, alpha=True); img.alpha_mode = 'CHANNEL_PACKED'; img.pixels.foreach_set(px.ravel()); img.pack()
    uv = (me.uv_layers[0] if me.uv_layers else me.uv_layers.new()).data
    for l in me.loops: v = me.vertices[l.vertex_index].co; uv[l.index].uv = v.x / half / 2 + .5, v.y / half / 2 + .5
    m = bpy.data.materials.new('M_BurpShadow_Picture'); m.use_nodes = True; m.surface_render_method = 'BLENDED'; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); p = t.nodes.new('ShaderNodeTexImage'); p.image = img; b.inputs['Roughness'].default_value = 1
    t.links.new(p.outputs['Color'], b.inputs['Base Color']); t.links.new(p.outputs['Alpha'], b.inputs['Alpha']); me.materials[0] = m; me.color_attributes.remove(paint)


for name, path in FILES.items():
    src, dst = os.path.join(art, path + '.blend'), os.path.join(out, name + '.glb')
    if (only and name not in only) or (os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(src)): continue
    bpy.ops.wm.open_mainfile(filepath=src, load_ui=False)
    bpy.context.scene.frame_set(1)
    if name in ('team-shirts', 'bank-loose'): bpy.context.scene.render.fps = 30  # what their moves are made for, not what the files say
    for o in bpy.data.objects: o.hide_viewport = o.hide_viewport and name not in ('team-shirts', 'flatmates', *ONLY)  # the lighter shirts and all loose pieces are hidden
    for c in bpy.data.collections: c.hide_viewport = c.hide_viewport and name not in ONLY
    if name == 'norbert-loose': drive()
    if name == 'surfer-dive': bones_only()
    if name == 'plughole-burps': soft_shadow()
    if name in AT_TOWERS:
        for o in bpy.context.view_layer.objects: o.select_set(False)  # the tongue was saved while it was selected
    chosen = []
    for o in bpy.data.objects:
        if o.name not in bpy.context.view_layer.objects or name in ONLY and (not o.name.startswith(ONLY[name]) or re.search('_LOD[1-9]', o.name) and name not in LIGHT): continue
        o.hide_set(False); o.select_set(False)
        if o.type not in ('MESH', 'ARMATURE', 'EMPTY') or o.get('icon_only') or name not in finds_pieces.FILES and o.name.startswith(SKIP) and not (name == 'seagull-swarm' and o.name.startswith('Gull')) or any('Studio' in c.name for c in o.users_collection): continue
        if name.startswith(('surfer-', 'breaker-')) and name != 'surfer-crowd' and not (o.type == 'ARMATURE' or (o.parent and o.parent.type == 'ARMATURE')): continue
        o.select_set(True); chosen.append(o)
    for o in chosen:
        for t in o.animation_data.nla_tracks if o.animation_data else (): t.mute = False
    bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=dst + '.tmp.glb', export_format='GLB', use_selection=True, export_yup=True, export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_apply=False, export_morph=False,
                              export_optimize_animation_size=False, export_optimize_animation_keep_anim_object=True, export_optimize_animation_keep_anim_armature=True, export_image_format='NONE' if name in AT_TOWERS else 'AUTO')
    os.replace(dst + '.tmp.glb', dst)
    print('WEAPONS', name, len(chosen), 'objects', os.path.getsize(dst) // 1024, 'KB', flush=True)
