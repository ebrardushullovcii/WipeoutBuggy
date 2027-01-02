"""Puts the game, its pictures, fonts and sounds into one file that opens with a double click: python3 pack.py. Needs Pillow, fontTools with brotli, and ffmpeg for the sounds.
Every picture the tower defense could ask for goes in, as long as it exists, so new towers and riders need nothing here."""
import base64, io, json, pathlib, re, subprocess, sys
from PIL import Image
from fontTools import subset
from fontTools.ttLib import TTFont
here = pathlib.Path(__file__).parent; root = here.parents[1]; art = root / 'art'; screens = art / 'screens'; out = here / 'out'; out.mkdir(exist_ok=True)
code = (root / 'Game/Source/WipeoutBuggy/MenuKit.cpp').read_text() + '"rope"' + ''.join(f.read_text() for f in sorted((root / 'Game/Source/WipeoutBuggy').glob('Tide*')))
files = {}
for folder in (screens / 'img/icons', screens / 'unreal', screens / 'unreal/towers', screens / 'img/props'):
    for f in sorted(folder.glob('*.png')): files[f.stem] = f
for f in (screens / 'img/bg').glob('*.jpg'): files[f.stem] = f
photos = {f.stem: f for f in (screens / 'islands').glob('place-*.jpg')}; files.update(photos)
quoted = set(re.findall(r'"([a-z][a-z0-9~-]*)"', code)); towers = quoted & {re.sub(r'-0$', '', n) for n in files if n.endswith('-0')}
names = {n for n in files if n in quoted or any(n.startswith(t + '-') and re.fullmatch(r'(0|[abc]\d)', n[len(t) + 1:]) for t in towers) or n in {'tower-' + q for q in quoted} | {'enemy-' + q for q in quoted} | {'card-' + q for q in quoted}} | {f'plate-{p}' for p in ('navy', 'navy-rivets', 'red', 'teal', 'mustard', 'cream', 'off', 'focus')}
names |= set(photos); big = {'overview', 'title', *photos}; meta = {'art': {}, 'sheets': [], 'sounds': [], 'up': []}; pack = {}
def small(n):
    im = Image.open(files[n]); full = im.size; im = im.convert('RGB' if n in big else 'RGBA'); most = 620 if n in photos else 960 if n in big else 420 if n.startswith('plate') else 230
    k = min(1, most / max(full)); return im.resize((max(1, round(full[0] * k)), max(1, round(full[1] * k))), Image.LANCZOS), full
pics = sorted(((n, *small(n)) for n in names), key=lambda p: (-p[1].height, p[0])); SIDE = 2048; sheet = None
for n, im, full in pics:
    if sheet and x + im.width > SIDE: x, y, row = 0, y + row + 2, 0
    if not sheet or y + im.height > SIDE: sheet = Image.new('RGBA', (SIDE, SIDE)); meta['sheets'].append(sheet); x = y = row = 0
    sheet.paste(im, (x, y)); meta['art'][n] = [len(meta['sheets']) - 1, x, y, *im.size, *full]; x += im.width + 2; row = max(row, im.height)
for i, s in enumerate(meta['sheets']): b = io.BytesIO(); s.crop((0, 0, SIDE, s.getbbox()[3])).save(b, 'WEBP', quality=86, method=4); pack[f'sheet{i}.webp'] = b.getvalue()
meta['sheets'] = [n for n in pack]
# The pictures from Unreal. sprites.py leaves them in pics/, which isn't in Git. What the page needs of them is in real/, which is, and only gets made anew when pics/ is there.
pics, real = here / 'pics', here / 'real'; first = len(meta['sheets'])
if (pics / 'index.json').exists():
    real.mkdir(exist_ok=True); note = {'pics': json.loads((pics / 'index.json').read_text()), 'at': {}}; made = []; sheet = None
    for f in real.glob('*.webp'): f.unlink()
    for n, im in sorted(((n, Image.open(pics / (n + '.png')).convert('RGBA')) for n in note['pics']), key=lambda p: (-p[1].height, p[0])):
        if sheet and x + im.width > SIDE: x, y, row = 0, y + row + 2, 0
        if not sheet or y + im.height > SIDE: sheet = Image.new('RGBA', (SIDE, SIDE)); made.append(sheet); x = y = row = 0
        sheet.paste(im, (x, y)); note['at'][n] = [len(made) - 1, x, y, *im.size]; x += im.width + 2; row = max(row, im.height)
    for i, s in enumerate(made): s.crop((0, 0, SIDE, s.getbbox()[3])).save(real / f'real{i}.webp', quality=72, alpha_quality=70, method=6)
    for f in pics.glob('isle*.png'):
        im = Image.open(f); im = im if 'play' in f.stem else im.resize((im.width * 2 // 3, im.height * 2 // 3), Image.LANCZOS); im.save(real / (f.stem + '.webp'), quality=76, method=6)
    (real / 'real.json').write_text(json.dumps(note, separators=(',', ':')))
note = json.loads((real / 'real.json').read_text()); meta['pics'] = note['pics']; meta['isles'] = sorted(f.stem for f in real.glob('isle*.webp'))
for n, (i, x, y, w, h) in note['at'].items(): meta['art'][n] = [first + i, x, y, w, h, w, h]
for f in real.glob('*.webp'): pack[f.name] = f.read_bytes()
meta['sheets'] += [f'real{i}.webp' for i in range(len(list(real.glob('real*.webp'))))]
for name, file in (('Sign', 'BowlbyOne-Regular'), ('Barlow7', 'BarlowSemiCondensed-Bold'), ('Barlow8', 'BarlowSemiCondensed-ExtraBold'), ('Barlow9', 'BarlowSemiCondensed-Black')):
    font = TTFont(screens / 'fonts' / (file + '.ttf')); meta['up'].append(font['hhea'].ascent / font['head'].unitsPerEm)
    o = subset.Options(); o.flavor = 'woff2'; s = subset.Subsetter(o); s.populate(unicodes=[*range(32, 127), 0xD7, 0xB7, 0x2013, 0x2019, 0x2026, 0x2212]); s.subset(font); font.flavor = 'woff2'; b = io.BytesIO(); font.save(b); pack[name + '.woff2'] = b.getvalue()
heard = set(re.findall(r'TEXT\("([a-z]+_[a-z0-9_]+)"\)', code)) | {'ui_denied', 'ui_hop'}
for voice in re.findall(r'TEXT\("([a-z_]+)"\)', code[code.index('People['):].split(';')[0]): heard |= {f'{voice}_{w}' for w in ('start', 'boost', 'ouch', 'win', 'lose')}
for f in sorted((art / 'sound/effects').glob('*.wav')):
    if f.stem in heard or re.sub(r'_\d\d$', '', f.stem) in heard:
        meta['sounds'].append(f.stem); pack[f.stem + '.mp3'] = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-ac', '1', '-ar', '32000', '-b:a', '56k', '-f', 'mp3', '-'], capture_output=True, check=True).stdout
music = art / 'sound/music'; parts = {'tune_calm': ['music_tide_build'], 'tune_groove': ['music_tide_1_groove'], 'tune_full': ['music_tide_2_drive', 'music_tide_3_tune'], 'tune_boss': ['music_tide_5_boss']}
parts = {n: of for n, of in parts.items() if all((music / (f + '.wav')).exists() for f in of)}  # art/sound/tide.py makes them. Without them the page is quiet
for n, of in parts.items():
    # As long as the song and a little more, so that the page can loop over the seam.
    ins = [x for f in of for x in ('-stream_loop', '1', '-i', str(music / (f + '.wav')))]; mix = [] if len(of) == 1 else ['-filter_complex', f'amix=inputs={len(of)}:normalize=0']
    pack[n + '.mp3'] = subprocess.run(['ffmpeg', '-v', 'error', *ins, *mix, '-t', '72.3', '-ac', '1', '-ar', '32000', '-b:a', '48k', '-f', 'mp3', '-'], capture_output=True, check=True).stdout
meta['tunes'] = list(parts); meta['sounds'] += list(parts)
pack['meta.json'] = json.dumps(meta, separators=(',', ':')).encode(); pack['tide.wasm'] = (out / 'tide.wasm').read_bytes()
data = ''.join(f'<script type="text/plain" id="file-{n}">{base64.b64encode(b).decode()}</script>\n' for n, b in pack.items())
load = "<script>window.FILES = async n => { const s = atob(document.getElementById('file-' + n).textContent), b = new Uint8Array(s.length); for (let i = 0; i < s.length; ++i) b[i] = s.charCodeAt(i); return b.buffer; };</script>\n"
to = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else out / 'tide.html'; safe = lambda t: t.replace('</script', '<\\/script')
to.write_text((here / 'page.html').read_text() + data + load + '<script>' + safe((out / 'tide.js').read_text()) + '</script>\n<script type="module">' + safe((here / 'page.js').read_text()) + '</script>\n')
print(to, round(to.stat().st_size / 1e6, 1), 'MB;', len(names), 'pictures,', len(meta['sheets']), 'sheets,', len(meta['sounds']), 'sounds;', {k: len(v) // 1000 for k, v in pack.items() if len(v) > 60000})
