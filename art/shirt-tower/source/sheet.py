"""Where everything sits on the one colour map (4096 px). Shared by paint.py and kit.py. x, y, w, h in pixels from the top left."""
SIZE = 4096
ROWS = [(1024, 'shirt:2048 skin:2048'),
        (1024, 'head:1024 sail:1024 team:1024 tactics/score:1024'),
        (512, 'dye sock plate free nobody used can iris'),
        (512, 'aqua orange red ivory blue steel gold wood'),
        (512, 'ply foam rub mouth card coat glow part'),
        (512, 'pitch/sand tape/contract iron/rope water/white pink/lemon bark/beige starch/tongue fan/numbers')]
TILES = {}
y = 0
for h, row in ROWS:
    x = 0
    for item in row.split():
        names, _, w = item.partition(':')
        w = int(w or 512)
        names = names.split('/')
        for i, n in enumerate(names):
            TILES[n] = (x, y + i * h // len(names), w, h // len(names))
        x += w
    assert x == SIZE, (row, x)
    y += h
assert y == SIZE
NAMES = list(TILES)
