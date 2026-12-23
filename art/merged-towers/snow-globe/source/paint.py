"""Paints the colour map (4096) and the roughness/metal map (2048) of the new parts: python paint.py

The recipe and the drawing board are the ones of the Speed Trap: hand painted, a bit worn. Needs Pillow and NumPy.
"""
import importlib.util
import os
import sys
from math import cos, pi, sin, tau

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from tiles import GRID, NAMES                                                       # noqa: E402

spec = importlib.util.spec_from_file_location('board', os.path.dirname(HOME) + '/speed-trap/source/paint.py')
board = importlib.util.module_from_spec(spec)
spec.loader.exec_module(board)                                                       # it reads the same `tiles`, so its board has the size of this map

board.COLOUR.clear()
# penguin and fan keep their colours: the same numbers as in freezer/source/paint.py and the water cannon
board.COLOUR.update(
    red='e23a2c', ivory='fbf0d2', gold='e6a12c', navy='1e3359', teal='18adaa', orange='f39a25', wood='b4622f', steel='acc9d6', snow='f3fbff', ice='8fe9fb', sand='ecc88c', berry='b3243f',
    blue='1e3359', leaf='2f9b4e', leafdark='1b7046', trunk='a8663a', yellow='ffc62e', water='25a5dd', stripe='e23a2c', wind='eefaff', pink='f58f8a', rub='131a28', white='ffffff', knit='19a5a3',
    bulb='ffd98a', frost='c9f1fb', rope='d6b06c', drum='2aa6d8', bottom='1e3359')
board.ROUGH.update(snow=205, ice=45, sand=230, water=45, knit=215, wind=150, frost=90, rope=205, red=95, navy=100, blue=105, white=90, eye=45, leaf=150, leafdark=150, drum=60, rub=80, tag=170, berry=190)
board.METAL.clear()
board.METAL.update(steel=190, gold=185)
board.CLEAN.clear()
board.CLEAN.update({'bulb', 'white', 'eye', 'wind', 'rub', 'snow', 'ice', 'water', 'drum'})
board.PAPER.clear()
board.PAPER.update({'tag', 'sand'})
board.CLOTH.clear()
board.CLOTH.update({'berry'})
board.SIGNS.clear()
board.SIGNS.update({'wish_a', 'wish_b', 'shake', 'side', 'small', 'bottom', 'stripe'})
BOLD = 'BarlowSemiCondensed-Black'


def flake(t, x, y, r, c, w=.12):
    for j in range(6):
        a = j * pi / 3
        at = lambda along, side: (x + r * (cos(a) * along - sin(a) * side), y + r * (sin(a) * along + cos(a) * side))
        t.line([at(0, 0), at(1, 0)], c, r * w)
        for s in (-1, 1): t.line([at(.45, 0), at(.74, .27 * s)], c, r * w * .9)


def two(t, right, x, y, words, w, h, c, face='BowlbyOne-Regular'):
    """Words on a sign that is two tiles wide. x runs from 0 to 2000."""
    t.text(x - 1000 * right, y, words, w, h, c, face)


def art(t):
    name, q = t.name, t.random.uniform
    if name in ('wood', 'trunk'):
        for _ in range(70):
            x, p = q(0, 1000), q(0, 8)
            t.line([(x + 6 * sin(y / 108 + p), y) for y in range(0, 1010, 10)], t.random.choice(['9c4a21', 'c0703a', 'cf8147']), t.random.randint(2, 8))
        if name == 'trunk':
            for y in range(0, 1000, 125): t.box(0, y, 1000, y + 26, '7c4526')
    if name == 'stripe':
        for x in range(0, 1000, 250): t.box(x + 125, 0, x + 250, 1000, 'ivory')
    if name == 'knit':
        for y in range(0, 1000, 50):
            for x in range(0, 1000, 50):
                t.line([(x + 4, y + 6), (x + 25, y + 40), (x + 46, y + 6)], '0f8685' if (x // 50) % 5 else 'f3a63a', 9)
    if name == 'ice':
        for _ in range(38):
            x, y = q(0, 1000), q(0, 1000)
            t.shape([(x, y), (x + q(10, 60), y + q(-120, 160)), (x + q(30, 110), y + q(20, 140))], t.random.choice(['4fdefa', 'ddfbff', '6fd6f2']))
    if name == 'snow':
        for _ in range(26): t.oval(q(0, 1000), q(0, 1000), q(20, 130), t.random.choice(['fbfeff', 'e6f5fc', 'eef9ff']), q(15, 60))
    if name == 'drum':                                                                  # the glass of the little water tank
        t.box(0, 0, 1000, 330, '7fdcf0'); t.box(0, 330, 1000, 400, 'e9fbff')
        for _ in range(26): t.oval(q(0, 1000), q(420, 980), q(8, 26), '8fe0f7')
    if name == 'eye':
        t.oval(500, 500, 500, 'e6a12c'); t.oval(500, 500, 430, 'fffaf0'); t.oval(500, 520, 285, '17908f'); t.oval(500, 520, 190, '0f1722'); t.oval(585, 420, 78, 'ffffff')
    if name in ('wish_a', 'wish_b'):                                                    # WISH YOU WERE HERE, over two tiles
        r = name == 'wish_b'
        edge = lambda inset, c: t.box(inset if not r else -200, inset, 1200 if not r else 1000 - inset, 1000 - inset, c, 90)
        t.box(0, 0, 1000, 1000, 'navy'); edge(26, 'gold'); edge(62, 'navy'); edge(92, '2a4a7c')
        two(t, r, 1000, 335, 'WISH YOU', 1240, 330, 'ivory')
        two(t, r, 1000, 700, 'WERE HERE', 1500, 330, 'yellow')
        for x, y, s in ((205, 270, 92), (1800, 270, 92)): flake(t, x - 1000 * r, y, s, 'frost')
    if name == 'tag':                                                                   # the price tag on the globe
        t.box(0, 0, 1000, 1000, 'yellow'); t.box(40, 40, 960, 960, 'fff6de', 60)
        t.text(500, 330, 'REAL', 640, 170, 'red'); t.text(500, 520, 'TOURISTS', 820, 170, 'red'); t.text(500, 690, 'INSIDE!', 600, 130, 'red')
        t.text(500, 870, 'ONLY 1.99', 620, 100, 'navy')
    if name == 'shake':
        t.frame((0, 0, 'red'), (36, 70, 'ivory'), (66, 54, 'red'))
        t.text(500, 215, 'PLEASE', 560, 150, 'ivory'); t.text(500, 420, 'DO NOT', 700, 190, 'ivory'); t.text(500, 685, 'SHAKE', 800, 270, 'yellow')
        t.text(500, 890, 'THE TOURISTS', 620, 76, 'ivory', BOLD)
    if name == 'side':                                                                  # on the collar, so it goes round with the globe. Drawn for a strip 3 x 1
        t.box(0, 0, 1000, 1000, 'ivory')
        for x in (110, 890): t.shape([(x, 120), (x + 82, 520), (x + 34, 520), (x + 34, 880), (x - 34, 880), (x - 34, 520), (x - 82, 520)], 'red')
        t.text(500, 500, 'THIS SIDE UP', 580, 520, 'navy')
    if name == 'small':
        t.box(0, 0, 1000, 500, 'teal'); t.box(16, 24, 984, 476, 'ivory', 30); t.text(500, 180, 'TRAVEL SIZE', 860, 190, 'navy'); t.text(500, 370, 'TOURIST SOLD SEPARATELY', 840, 92, 'red', BOLD)
        t.box(0, 500, 500, 1000, 'gold'); t.text(250, 650, 'PLAY', 340, 120, 'navy'); t.text(250, 830, 'MUSIC', 400, 130, 'navy')
        t.box(500, 500, 1000, 1000, 'red'); t.text(750, 690, 'TOURIST', 430, 150, 'ivory'); t.text(750, 860, 'HANDLE WITH CARE', 420, 70, 'ivory', BOLD)
    if name == 'bottom':                                                                # you only see it when the globe is upside down
        t.oval(500, 500, 470, 'ivory'); t.oval(500, 500, 440, 'navy')
        t.text(500, 330, 'NOT', 380, 150, 'yellow'); t.text(500, 500, 'DISHWASHER', 720, 130, 'ivory'); t.text(500, 670, 'SAFE', 420, 150, 'yellow')
        flake(t, 500, 835, 60, 'ice')
    if name == 'pink':
        t.box(0, 0, 1000, 1000, 'pink')
    if name == 'frost':
        for _ in range(9): flake(t, q(80, 920), q(80, 920), q(60, 130), 'ffffff', .09)


if __name__ == '__main__':
    S = board.S
    size = GRID * S
    paint, orm = Image.new('RGB', (size, size)), Image.new('RGB', (size, size))
    for i, name in enumerate(NAMES):
        t = board.Tile(name, 90 + i)
        art(t)
        for sheet, tile in zip((paint, orm), board.finish(t, 900 + i)):
            sheet.paste(tile, (i % GRID * S, i // GRID * S))
    os.makedirs(HERE + '/maps', exist_ok=True)
    os.makedirs(HOME + '/work', exist_ok=True)
    paint.resize((4096, 4096), Image.LANCZOS).save(HERE + '/maps/SnowGlobe_Paint.png')
    orm.resize((2048, 2048), Image.BILINEAR).save(HERE + '/maps/SnowGlobe_ORM.png')
    paint.resize((1400, 1400), Image.LANCZOS).save(HOME + '/work/atlas.png')
