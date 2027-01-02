"""Builds MPC_TreeFade and wires smooth camera-to-car sightline fade onto trees, big plants, and flags across all 8 maps.

Runs by itself inside the Unreal editor (no map or Blender re-import needed):
    UnrealEditor-Cmd WipeoutBuggy.uproject -ExecutePythonScript=Game/Tools/build_tree_fade.py

What it changes:
  1. Creates/updates /Game/Art/Materials/MPC_TreeFade (Eye, Car, Fade vector parameters).
  2. Rebuilds M_Plant_Tree, M_Leaf, and M_Prop_Fade (and /Game/Art/One/Plants/M_Plant_Tree if present) to read MPC_TreeFade
     via Tools/shaders/tree_fade.hlsl with ShadowReplace so shadows stay solid and calm.
  3. Upgrades big plants across all 8 maps (e.g. Myrtle, Heliconia, Agave, Azalea, Corn, Hedge, Sunflower, Bush, Reed,
     Ocotillo, Paddle, Youngfir, plus any plant >= 95 cm tall) from opaque M_Plant to M_Plant_Tree, while keeping low ground
     cover (Tuft, Moss, Fern, Poppy, Oats, Dune, Meadow, Tulip, Marigold, Goldgrass, Pumpkin, Barrel, Tumbleweed, Scatter)
     opaque on M_Plant.
  4. Gives non-gameplay cloth/flag/parasol/windsock/sail/umbrella/blown-palm meshes across all 8 maps twin MI_*_CamFade
     materials under /Game/Art/Materials/TreeFade (parented to M_Prop_Fade), never touching towers, surfers, ramps, gates,
     arches, ground, or signs with arrows.
"""
import os, re, traceback
os.environ['WB_STAGES'] = 'nothing'  # only load helpers from build_content.py
import unreal as ue

_tools = os.path.join(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()), 'Tools')
exec(compile(open(os.path.join(_tools, 'build_content.py'), encoding='utf8').read(), 'build_content.py', 'exec'))

TREE_FADE_DIR = '/Game/Art/Materials/TreeFade'
MAPS_ALL = ('Coast', 'Airport', 'Corn', 'Dam', 'Moon', 'Redwater', 'Ship', 'Ski')
# Flags, pennants, parasols, umbrellas, sails, windsocks, curtains and blown palms that can block the camera in rounds.
PROP_FADE_RE = re.compile(r'(flag|pennant|parasol|umbrella|windsock|sail|blown_palm|canopy|banner|bunting|curtain)', re.I)
# Never touch anything gameplay-critical: signs, ramps, kickers, gates, arches, towers, ground, roads, bridges, colliders.
PROP_SKIP_RE = re.compile(r'(sign|ramp|kicker|gate|arch|tower|ground|road|bridge|solid$|_paint$)', re.I)


def save_strict(asset, label=''):
    """Save an asset and raise immediately if Windows/Unreal cannot write the .uasset."""
    if not EAL.save_loaded_asset(asset, only_if_is_dirty=False):
        name = label or asset.get_path_name()
        raise RuntimeError(f'Failed to save asset (file locked?): {name}')


def rebuild_nanite_tree():
    """Keep /Game/Art/One/Plants/M_Plant_Tree in sync when Nanite OnePaint plants are present."""
    one_tree = '/Game/Art/One/Plants/M_Plant_Tree'
    if not EAL.does_asset_exist(one_tree):
        return None
    EAL.delete_asset(one_tree)
    m = EAL.duplicate_asset(f'{MATS}/M_Plant_Tree', one_tree)
    m.set_editor_property('used_with_nanite', True)
    MEL.recompile_material(m)
    save_strict(m, one_tree)
    say('tree fade', 'rebuilt Nanite', one_tree)
    return m


def upgrade_big_plants(tree_mat, one_tree_mat):
    """Assign M_Plant_Tree to all trees and big plants across all 8 maps; keep low ground cover opaque on M_Plant."""
    plain_mat = EAL.load_asset(f'{MATS}/M_Plant')
    changed = 0
    kept_small = 0
    for map_name in MAPS_ALL:
        pdir = '/Game/Art/Plants' if map_name == 'Coast' else f'/Game/Art/Maps/{map_name}/Plants'
        if not EAL.does_directory_exist(pdir):
            continue
        for asset_path in sorted(EAL.list_assets(pdir, recursive=False)):
            clean_path = asset_path.split('.')[0]
            mesh_name = clean_path.rsplit('/', 1)[-1]
            if mesh_name.startswith('Scatter'):
                continue
            mesh = EAL.load_asset(clean_path)
            if not isinstance(mesh, ue.StaticMesh):
                continue
            prefix = mesh_name.split('_')[0]
            box = mesh.get_bounding_box()
            tall_cm = float(box.max.z - box.min.z)
            slots = mesh.get_editor_property('static_materials')
            worn = [s.get_editor_property('material_interface').get_name() if s.get_editor_property('material_interface') else '' for s in slots]
            wants_fade = (prefix not in SMALL_PLANTS) and ((prefix in BIG_PLANTS) or ('M_Plant_Tree' in worn) or tall_cm >= 95.0)
            if not wants_fade:
                # Ensure small ground cover stays on opaque M_Plant if previously tagged.
                if plain_mat and 'M_Plant_Tree' in worn:
                    for i, s in enumerate(slots):
                        mesh.set_material(i, plain_mat)
                    save_strict(mesh, clean_path)
                kept_small += 1
                continue
            dirty = False
            for i, s in enumerate(slots):
                cur = s.get_editor_property('material_interface')
                if not cur or cur.get_path_name() != tree_mat.get_path_name():
                    mesh.set_material(i, tree_mat)
                    dirty = True
            if dirty:
                save_strict(mesh, clean_path)
                changed += 1
                say('big plant -> M_Plant_Tree', map_name, mesh_name, f'({tall_cm:.0f} cm)')
            # Keep Nanite OnePaint twin in sync if it exists.
            if one_tree_mat is not None:
                one_path = clean_path.replace('/Game/Art/', '/Game/Art/One/', 1)
                if EAL.does_asset_exist(one_path):
                    one_mesh = EAL.load_asset(one_path)
                    if isinstance(one_mesh, ue.StaticMesh):
                        one_dirty = False
                        for i, s in enumerate(one_mesh.get_editor_property('static_materials')):
                            cur_one = s.get_editor_property('material_interface')
                            if not cur_one or cur_one.get_path_name() != one_tree_mat.get_path_name():
                                one_mesh.set_material(i, one_tree_mat)
                                one_dirty = True
                        if one_dirty:
                            save_strict(one_mesh, one_path)
    say('big plants updated:', changed, 'small ground cover kept opaque:', kept_small)
    return changed


def make_cam_fade_mi(orig_mi, prop_fade_mat, cache):
    """Create or refresh a twin MI under /Game/Art/Materials/TreeFade parented to M_Prop_Fade."""
    key = orig_mi.get_path_name()
    if key in cache:
        return cache[key]
    base_name = orig_mi.get_name()
    # Keep names unique across maps if two maps have the same MI name.
    pkg_dir = key.rsplit('/', 1)[0]
    tag = ''
    if '/Maps/' in pkg_dir:
        tag = pkg_dir.split('/Maps/', 1)[1].split('/', 1)[0] + '_'
    mi_name = f'{base_name}_{tag}CamFade' if tag and not base_name.startswith(f'MI_{tag}') else f'{base_name}_CamFade'
    if not EAL.does_directory_exist(TREE_FADE_DIR):
        EAL.make_directory(TREE_FADE_DIR)
    mi = fresh(mi_name, TREE_FADE_DIR, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, prop_fade_mat)

    # Copy all scalar, vector and texture overrides from the original material instance (and its parent chain if _Both).
    src_chain = []
    cur = orig_mi
    while isinstance(cur, ue.MaterialInstanceConstant):
        src_chain.append(cur)
        cur = cur.get_editor_property('parent')
    two_sided = False
    phys = None
    for src in reversed(src_chain):
        for sp in src.get_editor_property('scalar_parameter_values'):
            MEL.set_material_instance_scalar_parameter_value(mi, sp.get_editor_property('parameter_info').get_editor_property('name'), sp.get_editor_property('parameter_value'))
        for vp in src.get_editor_property('vector_parameter_values'):
            MEL.set_material_instance_vector_parameter_value(mi, vp.get_editor_property('parameter_info').get_editor_property('name'), vp.get_editor_property('parameter_value'))
        for tp in src.get_editor_property('texture_parameter_values'):
            tex = tp.get_editor_property('parameter_value')
            if tex:
                MEL.set_material_instance_texture_parameter_value(mi, tp.get_editor_property('parameter_info').get_editor_property('name'), tex)
        over = src.get_editor_property('base_property_overrides')
        if over.get_editor_property('override_two_sided') and over.get_editor_property('two_sided'):
            two_sided = True
        pm = src.get_editor_property('phys_material')
        if pm:
            phys = pm
    if two_sided:
        over = mi.get_editor_property('base_property_overrides')
        over.set_editor_property('override_two_sided', True)
        over.set_editor_property('two_sided', True)
        mi.set_editor_property('base_property_overrides', over)
    if phys:
        mi.set_editor_property('phys_material', phys)
    MEL.update_material_instance(mi)
    save_strict(mi)
    cache[key] = mi
    return mi


def upgrade_flags_and_props(prop_fade_mat):
    """Give flags, pennants, parasols, umbrellas, sails, windsocks and curtains across all 8 maps M_Prop_Fade twins."""
    cache = {}
    changed_meshes = 0
    for map_name in MAPS_ALL:
        mdir = '/Game/Art/Map' if map_name == 'Coast' else f'/Game/Art/Maps/{map_name}/Meshes'
        if not EAL.does_directory_exist(mdir):
            continue
        for asset_path in sorted(EAL.list_assets(mdir, recursive=False)):
            clean_path = asset_path.split('.')[0]
            mesh_name = clean_path.rsplit('/', 1)[-1]
            if not PROP_FADE_RE.search(mesh_name) or PROP_SKIP_RE.search(mesh_name):
                continue
            mesh = EAL.load_asset(clean_path)
            if not isinstance(mesh, ue.StaticMesh):
                continue
            slots = mesh.get_editor_property('static_materials')
            dirty = False
            for i, s in enumerate(slots):
                cur = s.get_editor_property('material_interface')
                if not cur:
                    continue
                base = cur.get_base_material()
                if not base:
                    continue
                base_name = base.get_name()
                if base_name in ('M_Prop_Fade', 'M_Leaf', 'M_Plant_Tree'):
                    continue  # already uses MPC_TreeFade
                if base_name != 'M_Painted':
                    continue  # leave glass/water/special shaders untouched
                if isinstance(cur, ue.MaterialInstanceConstant):
                    twin = make_cam_fade_mi(cur, prop_fade_mat, cache)
                    mesh.set_material(i, twin)
                    dirty = True
                else:
                    mesh.set_material(i, prop_fade_mat)
                    dirty = True
            if dirty:
                save_strict(mesh, clean_path)
                changed_meshes += 1
                say('flag/prop -> M_Prop_Fade', map_name, mesh_name)
    say('flag/prop meshes updated:', changed_meshes, 'CamFade MIs created:', len(cache))
    return changed_meshes


try:
    mpc = ensure_tree_fade_mpc()
    save_strict(mpc, '/Game/Art/Materials/MPC_TreeFade')
    make_plant_materials()
    make_painted(('M_Leaf', 'M_Prop_Fade'))
    tree_mat = EAL.load_asset(f'{MATS}/M_Plant_Tree')
    leaf_mat = EAL.load_asset(f'{MATS}/M_Leaf')
    prop_fade_mat = EAL.load_asset(f'{MATS}/M_Prop_Fade')
    for mat in (tree_mat, leaf_mat, prop_fade_mat):
        save_strict(mat)
    one_tree_mat = rebuild_nanite_tree()
    n_plants = upgrade_big_plants(tree_mat, one_tree_mat)
    n_props = upgrade_flags_and_props(prop_fade_mat)
    EAL.save_directory(MATS, only_if_is_dirty=True, recursive=True)
    say('OK', 'tree fade', f'({n_plants} big plants, {n_props} flags/props)')
except Exception:
    ue.log_error('WB: FAILED tree fade\n' + traceback.format_exc())
