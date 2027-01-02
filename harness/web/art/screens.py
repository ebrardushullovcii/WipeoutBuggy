"""The pictures and fonts of the game's screens for the page, small. python screens.py <repo> <out folder>
Writes screens.bin and screens.json (what every screen needs) and photos.bin and photos.json (the big photos of the garage and the end). A picture keeps the size it has in the game by name, and may be smaller in the file."""
import io, json, pathlib, sys
from PIL import Image
repo, out = map(pathlib.Path, sys.argv[1:3]); art = repo / 'art' / 'screens'; all_ = {}
def look(folder, front='', most=512):
    for f in sorted((art / folder).glob('*.png')): all_[front + f.stem] = (f, most)
look('img/props'); look('img/icons', most=160); look('img/drivers', 'driver-'); look('cars', 'car-', 900); look('unreal', most=1024)
look('../trip-icons', most=160); all_.pop('overview', None)
for f in sorted((art / '../road-trip/lands').glob('trip-*.jpg')): all_[f.stem] = (f, 480)
all_.setdefault('chest-big', (art / 'img/props/chest.png', 512)); look('img/icons', most=160)
for n in ('attack', 'late', 'buggy-side', 'race-start', 'drive-open'): all_[n] = (art / 'img/bg' / f'{n}.jpg', 800)
for n, f in (('overview', 'screens/img/bg/overview.jpg'), ('title', 'screens/img/bg/title.jpg'), ('map-redwater', 'map-redwater/renders/look-harbour.png'), ('map-dam', 'map-dam/renders/look-01-town-and-dam.jpg'), *((f'map-{m}', f'map-{m}/renders/overview.jpg') for m in ('ship', 'corn', 'airport', 'ski', 'moon'))): all_[n] = (repo / 'art' / f, 960)
PHOTOS = ('attack', 'late', 'buggy-side', 'race-start', 'drive-open', 'overview', 'title')
sets = {'screens': [{}, b''], 'photos': [{}, b'']}
for name, (f, most) in all_.items():
    if name.startswith(('gamepad', 'minimap')): continue
    p = Image.open(f); photo = name in PHOTOS or name.startswith(('map-', 'trip-')) and f.suffix == '.jpg' or name.startswith('map-'); size = (1600, 1000) if name in PHOTOS else p.size; p = p.convert('RGB' if photo else 'RGBA'); k = min(1, most / max(p.size))
    if k < 1: p = p.resize((round(p.width * k), round(p.height * k)), Image.LANCZOS)
    b = io.BytesIO(); p.save(b, 'WEBP', quality=84, method=6, alpha_quality=90); b = b.getvalue(); s = sets['photos' if name.startswith('car-') or photo else 'screens']; s[0][name] = [*size, len(s[1]), len(b)]; s[1] += b
for n in ('BowlbyOne-Regular', 'BarlowSemiCondensed-Bold', 'BarlowSemiCondensed-ExtraBold', 'BarlowSemiCondensed-Black'):
    b = (art / 'fonts' / f'{n}.ttf').read_bytes(); s = sets['screens']; s[0]['font ' + n] = [0, 0, len(s[1]), len(b)]; s[1] += b
for n, (index, blob) in sets.items(): (out / f'{n}.bin').write_bytes(blob); (out / f'{n}.json').write_text(json.dumps(index, separators=(',', ':'))); print(n, len(index), round(len(blob) / 1e6, 2), 'MB')
