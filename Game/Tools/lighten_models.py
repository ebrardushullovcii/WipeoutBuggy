"""Gives the weapons, bosses, finds, items, cars, drivers and riders lighter versions for further away.

They had only their full model, however small they are on the screen: 541,000 triangles for one fire trail, 94,000 for the surfer king.
Unreal makes the lighter ones from the models that are already imported, see LighterTools.cpp. No Blender and no ArtCache.
An import does it for every new model by itself (build_round.py). For what was imported before, run Lighten-Models.ps1 once.

A lighter version shows only from where it differs by at most two dots on a 1440p screen, so up close nothing changes.
Models with raised letters are stricter, a quarter of a dot, and a few small signs keep only their full model: see LETTERS and FULL_ONLY.
Cars are always close to the camera, so they have stricter numbers of their own. Their lighter versions also leave out what nobody can see from outside, about a quarter of them.
Drivers and the rivals' riders have the same numbers. What is hidden and how far a version is off counts in every moment of their moves, so elbows and knees bend like before.
WB_MODELS=Whale,Nest,StretchLimo does only these, also if they have lighter versions already. WB_ANEW=1 does all of them again.
"""
import os, sys
import unreal as ue
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import import_memory  # Tools isn't on Unreal's list

PLACES = ('/Game/Art/Props', '/Game/Art/Crowd', '/Game/Art/Items')
PIECES = '/Game/Art/Pieces'  # a folder in there for each map's own models
OFF = (.5, 2., 5., 12., 30.)  # by how many cm a lighter version may differ
# At the driving camera these four babies are about 60 pixels tall. Give them a step
# between the close-up and the 2 cm version, keeping the same two-pixel limit.
ROOF_BABIES = ('Baby_Glare', 'Baby_Gurgle', 'Baby_Whistler', 'Baby_Max')
BABY_OFF = (OFF[0], .9, *OFF[1:])
DOTS = 2.  # on a 1440p screen. With those cm, that's from 3, 13, 32, 77 and 190 m away
CARS = ('/Game/Art/Car', '/Game/Art/One/car', '/Game/Art/Cars', '/Game/Art/Race/Rivals')
CAR_OFF = (.5, 2., 5., 12.)  # none begins near the 8.4 m of the camera behind the car, or it would change back and forth
CAR_DOTS = 1.  # from 6, 26, 64 and 154 m away
RIVAL_OFF = (.5, 1.2, 2., 5., 12.)  # rivals come and go, and thinning by .5 saves them too little to count, so they get one from 15 m
PEOPLE = ('/Game/Art/Driver', '/Game/Art/Rider', '/Game/Art/Drivers', '/Game/Art/Race/Riders')
WORTH = 300  # models with fewer triangles than this stay as they are
# Models whose shape comes from their paint and not from their points. At rest they are a flat sheet, and thinning a flat sheet leaves a few big triangles.
# The paint then lifts only their corners: from the Dam's road the great wave stood on the horizon as a row of white pyramids. So these keep their one full version.
SHAPED_BY_PAINT = {'Fin_GreatWave': 'flat at rest, M_GreatWave bends it into a wave by its second and third UVs'}

# Models with raised letters. Two dots are half a stroke as soon as a word is about 24 dots tall, and then "BATH TIME" reads "BAYN VIME".
# So their lighter versions show eight times further away: only from where they differ by a quarter of a dot.
# A model belongs here if any of its words is modelled and not painted. Add it when you build one.
LETTERS = {
    # the Coast's storm tide and Redwater's Drop
    'Show_BigCheese': 'POP on his bucket, JUDGE on his hat', 'Show_SignToday': 'TODAY!', 'Show_StartNow': 'STARTED! ONLY 115 YEARS LATE', 'Show_StandToday': 'TODAY!', 'Show_Rower': 'his number, 1911',
    # the Dam's finale
    'Fin_SoapSurfer': 'KING SIZE', 'Fin_RideRing': 'the words around the ring', 'Fin_LiftFridge': 'BRRR',
    **{f'Fin_Lift{n}': 'the sign on its beacon' for n in ('Jetty', 'Sofa', 'Bathtub', 'Washer', 'Roof')},
    'Fin_DamLeak': 'TEMPORARY FIX 1974 on the plaster', 'Fin_DamBurst': 'GUARD on his bed, and the plaster', 'Fin_PlugholeToys': 'UNSINKABLE 7', 'Fin_TollBooth': 'TOLL, and GUARD: ASLEEP', 'Fin_TollPaper': 'the word on the barrier', 'Fin_PipeTub': 'H2O!',
    # weapons
    'StrikeSign': 'STRIKE', 'BurpWord': 'BURP', 'Boo_Word': 'BOO!',
    # signs that weapons, finds and towers put up. Where the words are only painted this costs nothing but a few triangles
    **{n: 'a sign' for n in ('Find_Sign', 'InspectionSign', 'Stack_Sign', 'Sublet_Sign', 'Sign_Ground', 'Sign_Ground_2', 'Sign_Ground_3')},
    # the ship and the ski slope
    'Quartet': 'BY REQUEST: ANOTHER WALTZ, and TIPS', 'Sweeper': 'ICE on the vest', **{f'Ice_Cube_{i}': 'PROPERTY OF THE BAR' for i in range(5)},
    'Slope_Pennant': 'SHH!', **{f'Ski_Pupil_{n}': 'the L plate' for n in 'ABC'},
    # the corn field
    'Critics': 'ART CRITICS', 'Farm_Board': 'BEST CIRCLE OF THE EVENING', 'Combine': 'HOLY COMBINE, and MOO 1', 'Kelvin_Job': 'ASSISTANT', 'Hat_TinFoil': 'NICE TRY, MARTIANS', 'Hat_HensNest': 'OCCUPIED',
    # the moon's hats
    'Hat_MoonBoot': 'ONE GIANT LEFT', 'Hat_TinfoilHat': 'THEY ARE CHEESE', 'Hat_FishBowl': 'MAYOR',
}
# The ghost shopping cart's -50%, one model for each of its parts. The critics' and Big Cheese's score cards. The boards that cars ride on in the Dam's finale, most have a joke on them.
LETTER_STARTS = ('GhostPrice_', 'Critics_Card_', 'Show_Score', 'Fin_Board_')
LETTER_DOTS = .25
# These stand once on a map, close to where the car starts, and their letters are small. They keep only their full model.
FULL_ONLY = {'Show_Barry': 'the sea forecast in letters 23 cm high, 12 m from the garage', 'Queue_Sign': 'QUEUE STARTS HERE in letters 22 cm high'}
LETTER_MARK = '1'  # on the mesh, so the tool knows which ones it has already done this way. Raise it when LETTER_DOTS changes


def strict(name): return name in LETTERS or name.startswith(LETTER_STARTS)


def settled(mesh, name=None):
    """Whether a model that has lighter versions needs nothing more. One with raised letters does, until it has been here."""
    name = name or mesh.get_name()
    if name in FULL_ONLY: return mesh.get_num_lods() == 1
    return mesh.get_num_lods() > 1 and (not strict(name) or ue.EditorAssetLibrary.get_metadata_tag(mesh, 'Letters') == LETTER_MARK)


def leave(path, there):
    """Most surfers bring their own versions as models of their own, called _0 to _3. Those stay, and only the last one gets more, if there is no _3. there(path) says whether another model exists."""
    name = path.rsplit('/', 1)[-1]
    if '/Crowd/' not in path or name[-2:] not in ('_0', '_1', '_2', '_3'): return False
    return name.endswith('_3') or there(f'{path[:-1]}{int(name[-1]) + 1}')


def lighten(mesh, name=None):
    """Returns the triangles of every version, the full one first. The mesh isn't saved."""
    if (name or mesh.get_name()) in SHAPED_BY_PAINT or mesh.get_num_triangles(0) < WORTH or mesh.get_editor_property('nanite_settings').enabled: return [mesh.get_num_triangles(0)]
    name = name or mesh.get_name()
    if name in FULL_ONLY:
        if mesh.get_num_lods() > 1: ue.LighterTools.lighten(mesh, [], DOTS)  # takes away the ones it has
        return [mesh.get_num_triangles(0)]
    off = BABY_OFF if name in ROOF_BABIES else OFF
    made = list(ue.LighterTools.lighten(mesh, off, LETTER_DOTS if strict(name) else DOTS))
    if strict(name): ue.EditorAssetLibrary.set_metadata_tag(mesh, 'Letters', LETTER_MARK)
    if not made: raise RuntimeError(f'{name or mesh.get_name()}: no lighter versions')
    return made


def numbers(path):
    """By how many cm the versions of a car, driver or rider may differ, and what marks that they are there. Raise the mark when the numbers change."""
    if '/Race/' in path: return RIVAL_OFF, '2'
    return CAR_OFF, '2' if '/One/' in path else '1'  # the first lighter one-paint buggy had stripes of wrong paint on its wing


def lighten_car(mesh):
    """The same for a piece of a car. Versions it brought along are replaced. The mesh remembers that it has been here, and isn't saved."""
    if mesh.get_num_triangles(0) < WORTH or mesh.get_editor_property('nanite_settings').enabled: return [mesh.get_num_triangles(0)]
    off, mark = numbers(mesh.get_path_name()); made = list(ue.LighterTools.lighten(mesh, off, CAR_DOTS, True))
    if not made: raise RuntimeError(f'{mesh.get_name()}: no lighter versions')
    ue.EditorAssetLibrary.set_metadata_tag(mesh, 'Lighter', mark)
    return made


def lighten_person(folder):
    """The same for the one driver or rider in this folder, who moves like the clips next to them. Saves the mesh."""
    library = ue.EditorAssetLibrary; found = {}; off, mark = numbers(folder)
    for path in library.list_assets(folder, recursive=True): found.setdefault(str(library.find_asset_data(path).asset_class_path.asset_name), []).append(library.load_asset(path))
    if not found.get('AnimSequence'): raise RuntimeError(f'{folder} has no moves')
    for mesh in found.get('SkeletalMesh', []):
        made = list(ue.LighterTools.lighten_person(mesh, found['AnimSequence'], off, CAR_DOTS))
        if not made: raise RuntimeError(f'{folder}: no lighter versions')
        library.set_metadata_tag(mesh, 'Lighter', mark); library.save_loaded_asset(mesh, False)
        ue.log(f'WB: {folder[10:]}: ' + ' / '.join(str(m) for m in made))
        return made


def main():
    library = ue.EditorAssetLibrary
    only = [n for n in os.environ.get('WB_MODELS', '').split(',') if n]
    before = after = done = 0
    for place in PLACES + (PIECES,) + CARS:
        if not library.does_directory_exist(place): continue
        car = place in CARS
        for path in sorted(p.split('.')[0] for p in library.list_assets(place, recursive=car or place == PIECES)):
            if only and not {path.rsplit('/', 1)[-1], path.rsplit('/', 2)[-2], path[10:]} & set(only): continue
            if str(library.find_asset_data(path).asset_class_path.asset_name) != 'StaticMesh' or leave(path, library.does_asset_exist): continue
            mesh = library.load_asset(path)
            if (library.get_metadata_tag(mesh, 'Lighter') == numbers(path)[1] if car else settled(mesh)) and not only and not os.environ.get('WB_ANEW'): continue
            had = mesh.get_num_lods()
            made = lighten_car(mesh) if car else lighten(mesh)
            if len(made) == 1 and had == 1: continue
            library.save_loaded_asset(mesh, False)
            before += made[0]; after += made[-1]; done += 1
            ue.log(f'WB: {path[10:] if car else path.rsplit("/", 1)[-1]}: ' + ' / '.join(str(m) for m in made))
            if done % 40 == 0: mesh = None; ue.SystemLibrary.collect_garbage()
    for path in sorted({p.split('.')[0] for place in PEOPLE if library.does_directory_exist(place) for p in library.list_assets(place, recursive=True)}):
        folder = path.rsplit('/', 1)[0]
        if only and not {folder.rsplit('/', 1)[-1], folder[10:]} & set(only): continue
        if str(library.find_asset_data(path).asset_class_path.asset_name) != 'SkeletalMesh': continue
        if library.get_metadata_tag(library.load_asset(path), 'Lighter') == numbers(path)[1] and not only and not os.environ.get('WB_ANEW'): continue
        made = lighten_person(folder); before += made[0]; after += made[-1]; done += 1
    import_memory.after_tool()  # these are the import's own files, so it has to know they changed on purpose
    ue.log(f'WB: OK lighter models, {done} of them, {before} triangles in full and {after} far away')


if __name__ == '__main__': main()
