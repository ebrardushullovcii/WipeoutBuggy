"""The game's icons for the page's cards. python icons.py <repo> <out folder>"""
import base64, csv, glob, io, json, os, re, sys
from PIL import Image
repo, out = sys.argv[1:3]; there = os.path.join(repo, 'art', 'screens', 'unreal'); icons, none = {}, []
kebab = lambda n: re.sub(r'(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])', '-', n).lower()
def take(name, *files, size=144):
    for f in files:
        f = next((x for x in (os.path.join(there, 'icons', f + '.png'), os.path.join(repo, 'art', 'screens', 'img', 'icons', f + '.png'), os.path.join(repo, 'art', 'trip-icons', f + '.png'), os.path.join(there, f + '.png')) if os.path.exists(x)), None)
        if f: im = Image.open(f).convert('RGBA'); im.thumbnail((size, size), Image.LANCZOS); b = io.BytesIO(); im.save(b, 'WEBP', quality=84); icons[name] = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode(); return
    none.append(name)
rows = lambda t: csv.DictReader(open(os.path.join(repo, 'data', t + '.csv'), encoding='utf-8'))
for t in ('weapons', 'effects', 'super_weapons'):
    for r in rows(t): take(r['Name'], kebab(r['Name']), kebab(r['DisplayName'].replace(' ', '-')))
for r in rows('cars'):
    if r['Name'] != 'Buggy': take('Car' + r['Name'], 'car-' + kebab(r['Name']), size=192)
for r in rows('drivers'): take('Driver' + r['Name'], 'driver-' + kebab(r['DisplayName'].replace(' ', '-')), 'driver-' + kebab(r['Name']), size=160)
for r in rows('trip_cards'): take(r['Name'], kebab(r['Name']))
for r in rows('trip_shop'): take('Shop' + r['Name'], 'shop-' + kebab(r['Name']))  # the shop has a Magnet, and so has the game
for n in ('repair', 'lock', 'check', 'xp-star', 'gamepad'): take(''.join(w.capitalize() for w in n.split('-')), n)
there = os.path.join(repo, 'harness', 'web', 'art'); take('CarBuggy', 'buggy', size=192); there = os.path.join(repo, 'art', 'screens', 'unreal')
take('Logo', 'logo', size=640)
json.dump(icons, open(os.path.join(out, 'icons.json'), 'w'), separators=(',', ':')); print(len(icons), 'icons', os.path.getsize(os.path.join(out, 'icons.json')) // 1000, 'kB. None for', none)
