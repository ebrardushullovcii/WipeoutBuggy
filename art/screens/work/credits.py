"""Finds the author of every game-icons.net icon used and writes ../fonts-and-icons-credits.md"""
import json, urllib.request
g = json.load(open('glyphs.json'))
u = 'https://api.github.com/repos/game-icons/icons/git/trees/master?recursive=1'
tree = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'curl/8'}), timeout=40))['tree']
who = {}
for t in tree:
    p = t['path']
    if p.endswith('.svg'):
        a, *_, f = p.split('/')
        who.setdefault(f[:-4], a)
rows, miss = [], []
for k, (n, c) in sorted(g.items()):
    a = who.get(n)
    if not a: miss.append(n)
    rows.append(f'| `{k}.png` | {n} | {a or "see game-icons.net"} |')
open('../CREDITS.md', 'w').write(f"""# Fonts and icons: licenses

| What | Used for | Author | License |
|---|---|---|---|
| Bowlby One | Sign lettering | Vernon Adams | SIL Open Font License 1.1 (`fonts/OFL-BowlbyOne.txt`) |
| Barlow Semi Condensed | Numbers and all other text | Jeremy Tribby | SIL Open Font License 1.1 (`fonts/OFL-Barlow.txt`) |
| Stand-in stickers listed below | Weapons, effects, drivers, cars and parts without final art | game-icons.net authors | CC BY 3.0 |
| Weapon, effect and race item stickers | The first 6 weapons, 6 effects and 4 race items | This project (`weapons-and-items/icons`) | Own work |
| Everything else | Signs, tank face, life ring, surfboard, star, bolt, arrows, minimap, character stickers | This project | Own work |

Both fonts may be used and shipped in a commercial game. Keep their license files with the game and don't sell the fonts on their own.

CC BY 3.0 also allows commercial use, but the game must then show this credit: "Icons by the authors below, game-icons.net, CC BY 3.0, recolored and outlined." Replacing all stand-ins with own art removes that duty.

| File in `img/icons` | Original icon | Author |
|---|---|---|
""" + '\n'.join(rows) + '\n')
print(len(rows), 'icons, no author found for', miss, sorted({r.split('|')[3].strip() for r in rows}))
