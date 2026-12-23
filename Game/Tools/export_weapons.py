"""Writes the weapons' .blend files as GLB with every clip, without touching the art: blender -b --factory-startup -P export_weapons.py -- <art folder> <output folder> [name ...]

A file is only written again when its .blend is newer.
"""
import bpy, math, os, re, sys

art, out = sys.argv[sys.argv.index('--') + 1:][:2]
only = sys.argv[sys.argv.index('--') + 3:]
FILES = {
    'weapons': 'weapons-and-items/weapons', 'items': 'weapons-and-items/items',
    **{n: 'more-weapons/' + n for n in ('tornado-drift', 'bubble-blower', 'meteor-landing', 'fire-trail', 'loud-speakers', 'disco-ball', 'harpoon-chain', 'giant-octopus', 'inflatable-flamingo', 'surfer-actions', 'breaker-actions', 'ufo', 'crab-crew', 'frost-exhaust', 'laser-headlights', 'seagull-swarm', 'black-hole-drain')},
    **{n: 'whale-drop/' + n for n in ('whale', 'squashed-surfer', 'marks', 'splash', 'whale-signal')},
    **{n: 'super-weapons/' + n for n in ('pinball', 'tsunami', 'surfer-super')},
    **{n: f'evolutions/{n}/{n}' for n in ('joyride', 'wobbly-tower', 'strike', 'grabby-water', 'synchronised-sharks', 'sticky-ball', 'angry-palm', 'nest-egg', 'dizzy-board', 'frying-pan', 'dinosaur-boots', 'wall-of-sound', 'walkies')},
    **{n: 'last-weapons/' + n for n in ('ghost-cars', 'lightning-link', 'roof-tower', 'sunscreen-slick')}, 'tower-babies': 'tower-babies/tower-babies', 'saw-wheels': 'more-weapons/saw-wheels',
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
# The surprises: a chest that runs away, and what the water tank wears
FILES.update({'runaway-chest': 'finds/runaway-chest/runaway-chest', 'tank-hats': 'tank-hats/tank-hats'})
# The new cars' ghosts, and what a surfer does inside a hay bale
FILES.update({'lawnmower-ghost': 'lawnmower/lawnmower-ghost', 'bumper-car-ghost': 'bumper-car/bumper-car-ghost', 'surfer-baled': 'lawnmower/surfer-baled'})
FILES.update({'swan-boat-ghost': 'swan-boat/swan-boat-ghost', 'stretch-limo-ghost': 'stretch-limo/limo-ghost', 'red-carpet': 'stretch-limo/red-carpet'})
# Tank Topps: what enemies wear and do, and the shirt that flies, the only piece his own file gives
FILES.update({'team-shirts': 'shirt-tower/team-shirts', 'shirt-roll': 'shirt-tower/shirt-tower'})
# Clamantha's sack, coupon, contract and star, and Mr. Please on his feet
FILES['bank-loose'] = 'bank-tower/bank-tower'
# Sublet's sign, pots and mound, and the three small crabs
FILES.update({'sublet-loose': 'hermit-crab-tower/hermit-crab-tower', 'flatmates': 'hermit-crab-tower/flatmates'})
# Norbert's signs, umbrella and buses
FILES['norbert-loose'] = 'signpost-tower/signpost-tower'
ONLY = {'shirt-roll': ('X_Shirt_Roll',), 'bank-loose': ('X_', 'CL_Star'), 'sublet-loose': ('HC_Post', 'P4_Pot_L', 'P4_Pot_Broken', 'M6_Mound'), 'norbert-loose': ('Sign_Ground', 'Guide_Umbrella', 'Bus')}
if os.path.exists(os.path.join(art, 'super-weapons-cloud/crab-bombers/enemy-karts.blend')): FILES['enemy-karts'] = 'super-weapons-cloud/crab-bombers/enemy-karts'  # comes with pull request 131
if os.path.exists(os.path.join(art, 'super-weapons-cloud/flamingo-blender/smoothie.blend')): FILES['smoothie'] = 'super-weapons-cloud/flamingo-blender/smoothie'  # this one too
# What the two merged towers with Max Volume do to surfers. They come with pull request 137.
FILES.update({n: f'merged-towers/{d}/{n}' for d, n in (('go-with-the-flow', 'surfer-flow'), ('good-coach-bad-coach', 'surfer-coach')) if os.path.exists(os.path.join(art, 'merged-towers', d, n + '.blend'))})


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


for name, path in FILES.items():
    src, dst = os.path.join(art, path + '.blend'), os.path.join(out, name + '.glb')
    if (only and name not in only) or (os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(src)): continue
    bpy.ops.wm.open_mainfile(filepath=src, load_ui=False)
    bpy.context.scene.frame_set(1)
    if name in ('team-shirts', 'bank-loose'): bpy.context.scene.render.fps = 30  # what their moves are made for, not what the files say
    for o in bpy.data.objects: o.hide_viewport = o.hide_viewport and name not in ('team-shirts', 'flatmates', *ONLY)  # the lighter shirts and all loose pieces are hidden
    for c in bpy.data.collections: c.hide_viewport = c.hide_viewport and name not in ONLY
    if name == 'norbert-loose': drive()
    chosen = []
    for o in bpy.data.objects:
        if o.name not in bpy.context.view_layer.objects or name in ONLY and (not o.name.startswith(ONLY[name]) or '_LOD' in o.name): continue
        o.hide_set(False); o.select_set(False)
        if o.type not in ('MESH', 'ARMATURE', 'EMPTY') or o.get('icon_only') or name not in finds_pieces.FILES and o.name.startswith(SKIP) and not (name == 'seagull-swarm' and o.name.startswith('Gull')) or any('Studio' in c.name for c in o.users_collection): continue
        if name.startswith(('surfer-', 'breaker-')) and name != 'surfer-crowd' and not (o.type == 'ARMATURE' or (o.parent and o.parent.type == 'ARMATURE')): continue
        o.select_set(True); chosen.append(o)
    for o in chosen:
        for t in o.animation_data.nla_tracks if o.animation_data else (): t.mute = False
    bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=dst + '.tmp.glb', export_format='GLB', use_selection=True, export_yup=True, export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_apply=False, export_morph=False,
                              export_optimize_animation_size=False, export_optimize_animation_keep_anim_object=True, export_optimize_animation_keep_anim_armature=True, export_image_format='AUTO')
    os.replace(dst + '.tmp.glb', dst)
    print('WEAPONS', name, len(chosen), 'objects', os.path.getsize(dst) // 1024, 'KB', flush=True)
