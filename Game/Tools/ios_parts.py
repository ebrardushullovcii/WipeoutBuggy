"""Splits the iPhone package into parts, so an update only brings the parts that changed: Apple compares an app file by file.
Writes one list of packages per part to Saved/PhoneParts (Config/Mac/MacGame.ini names them), and writes
Build/IOS/FileOpenOrder/GameOpenOrder.log so IoStore lays out packages sequentially in startup -> Title -> Map -> Coast -> other maps read order.
Keep the chunk numbers: a folder that moves to another part makes both parts new for everybody. What stands in no part goes to the main file."""
import os

GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# The first line that fits counts.
PARTS = [
    (1, ['Art/Crowd/']),
    (2, ['Art/Race/Tracks/']),
    (3, ['Art/Race/']),
    (4, ['Art/Sound/']),
    (5, ['Art/Screens/']),
    (6, ['Art/Props/']),
    (7, ['Art/Parts/round/']),
    (8, ['Art/Parts/weapons/']),
    (9, ['Art/Parts/']),
    (10, ['Art/Merged/']),
    (11, ['Art/Towers/', 'Art/TowerSkins/', 'Art/TowerFade/']),
    (12, ['Art/Maps/', 'Art/Map/', 'Maps/']),
    (13, ['Art/Cars/', 'Art/Car/', 'Art/One/', 'Art/Drivers/', 'Art/Driver/', 'Art/Rider/']),
    # Remaining shared art stays out of chunk 0, so chunk 0 holds only code, tables, fonts, and global shaders.
    (14, ['Art/Materials/', 'Art/Effects/', 'Art/Water/', 'Art/Items/', 'Art/Pieces/', 'Art/Finds/', 'Art/Tank/', 'Art/Plants/', 'Art/Tricks/']),
]

TITLE_SCREENS = (
    'plate-', 'hazard-stripes', 'boost-full', 'title', 'logo-', 'garage-bolt', 'lock', 'check',
    'buggy', 'driver-nana-nitro', 'driver-',
)
MAP_PAGE_SCREENS = ('overview', 'map-', 'race-map', 'car-', 'part-', 'cannon-0', 'freezer-0', 'gusto-0', 'livewire-0')
TITLE_SOUNDS = ('music_title', 'title_', 'ui_', 'pick_')
BASE_TOWERS = ('watercannon', 'freezer', 'giantfan', 'lightningtower', 'towerbase_coast')
MAP_ORDER = ('coast', 'redwater', 'dam', 'ship', 'corn', 'airport', 'ski', 'moon')


def read_priority(rel_no_ext: str) -> tuple:
    """Orders packages from earliest read on cold boot (Title -> Map page -> Coast -> common -> other maps -> races)."""
    low = rel_no_ext.lower()
    base = os.path.basename(low)

    # 0: Data tables and UI fonts (read during engine/module init and first frame)
    if low.startswith('data/') or low.startswith('ui/fonts/'):
        return (0, low)

    # 1: Title screen UI textures & immediate UI/title sounds
    if low.startswith('art/screens/') and any(base.startswith(p) for p in TITLE_SCREENS):
        return (1, low)
    if low.startswith('art/sound/') and any(base.startswith(p) for p in TITLE_SOUNDS):
        return (1, low)

    # 2: Shared materials, water, tank, default Coast map, Buggy & NanaNitro
    if low == 'maps/coast':
        return (2, low)
    if low.startswith(('art/materials/', 'art/water/', 'art/tank/', 'art/maps/coast/', 'art/map/coast')):
        return (2, low)
    if low.startswith(('art/car/', 'art/cars/buggy', 'art/driver/', 'art/drivers/nananitro', 'art/one/car')):
        return (2, low)

    # 3: Map page & garage preview textures
    if low.startswith('art/screens/') and (any(base.startswith(p) for p in MAP_PAGE_SCREENS) or base.endswith('-0')):
        return (3, low)

    # 4: Early Coast gameplay: base crowd, base 4 towers, common FX/items/props/weapons, Coast sounds
    if low.startswith('art/crowd/') and ('desert' not in base and 'dam' not in base):
        return (4, low)
    if low.startswith('art/towers/') and any(k in low for k in BASE_TOWERS):
        return (4, low)
    if low.startswith(('art/effects/', 'art/items/', 'art/tricks/', 'art/finds/', 'art/props/', 'art/parts/weapons/', 'art/parts/round/')):
        return (4, low)
    if low.startswith('art/sound/') and not base.startswith(('music_race', 'race_')):
        return (4, low)

    # 5: Remaining towers, skins, cars, drivers, screens, plants
    if low.startswith(('art/towers/', 'art/towerskins/', 'art/towerfade/', 'art/cars/', 'art/drivers/', 'art/rider/', 'art/screens/', 'art/plants/', 'art/pieces/', 'art/parts/')):
        return (5, low)

    # 6: Other defense maps in progression order
    for idx, m in enumerate(MAP_ORDER[1:], start=1):
        if low == f'maps/{m}' or f'/{m}/' in low or base.endswith(m):
            return (6, idx, low)

    # 7: Merged towers (late rounds / endless)
    if low.startswith('art/merged/'):
        return (7, low)

    # 8: Races and race maps (opened only when racing)
    if low.startswith(('art/race/', 'maps/')) or 'race' in low:
        return (8, low)

    return (9, low)


if __name__ == '__main__':
    content = os.path.join(GAME, 'Content')
    out = os.path.join(GAME, 'Saved', 'PhoneParts')
    order_dir = os.path.join(GAME, 'Build', 'IOS', 'FileOpenOrder')
    os.makedirs(out, exist_ok=True)
    os.makedirs(order_dir, exist_ok=True)

    lists = {n: [] for n, _ in PARTS}
    order_entries = []
    for folder, _, files in os.walk(content):
        for file in files:
            stem, ending = os.path.splitext(file)
            rel_full = os.path.relpath(os.path.join(folder, file), content).replace(os.sep, '/')
            rel_no_ext = os.path.relpath(os.path.join(folder, stem), content).replace(os.sep, '/')
            if ending in ('.uasset', '.umap'):
                order_entries.append((read_priority(rel_no_ext), rel_full))
                for number, starts in PARTS:
                    if any(rel_no_ext.lower().startswith(s.lower()) for s in starts):
                        lists[number].append((read_priority(rel_no_ext), '/Game/' + rel_no_ext))
                        break
            elif rel_full.lower().startswith(('data/', 'ui/fonts/')):
                order_entries.append((read_priority(rel_no_ext), rel_full))

    for number, items in lists.items():
        items.sort(key=lambda x: x[0])
        with open(os.path.join(out, f'{number}.txt'), 'w', encoding='utf-8') as f:
            f.write('\n'.join(name for _, name in items) + '\n')

    order_entries.sort(key=lambda x: x[0])
    order_path = os.path.join(order_dir, 'GameOpenOrder.log')
    with open(order_path, 'w', encoding='utf-8') as f:
        for idx, (_, rel_full) in enumerate(order_entries):
            f.write(f'"../../../WipeoutBuggy/Content/{rel_full}" {idx}\n')

    print('parts:', ', '.join(f'{n}: {len(v)}' for n, v in lists.items()), f'| order: {len(order_entries)} files')
