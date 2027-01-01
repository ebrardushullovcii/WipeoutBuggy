"""Splits the iPhone package into parts, so an update only brings the parts that changed: Apple compares an app file by file.
Writes one list of packages per part to Saved/PhoneParts. Config/Mac/MacGame.ini names the lists, and Unreal reads them while cooking on the Mac.
Keep the numbers: a folder that moves to another part makes both parts new for everybody. What stands in no part goes to the main file."""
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

if __name__ == '__main__':
    content, out = os.path.join(GAME, 'Content'), os.path.join(GAME, 'Saved', 'PhoneParts')
    os.makedirs(out, exist_ok=True)
    lists = {n: [] for n, _ in PARTS}
    for folder, _, files in os.walk(content):
        for file in files:
            stem, ending = os.path.splitext(file)
            if ending not in ('.uasset', '.umap'): continue
            path = os.path.relpath(os.path.join(folder, stem), content).replace(os.sep, '/')
            for number, starts in PARTS:
                if any(path.lower().startswith(s.lower()) for s in starts): lists[number].append('/Game/' + path); break
    for number, names in lists.items():
        with open(os.path.join(out, f'{number}.txt'), 'w', encoding='utf-8') as f: f.write('\n'.join(sorted(names)) + '\n')
    print('parts:', ', '.join(f'{n}: {len(v)}' for n, v in lists.items()))
