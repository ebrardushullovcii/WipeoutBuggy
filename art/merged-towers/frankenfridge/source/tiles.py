"""Which paint sits where on the one map of the tower and its snowmen. Shared by paint.py and kit.py.
The map has 8 x 8 cells. A colour takes one cell, a sign takes a block of 2 x 2."""
GRID = 8
SIGNS = 'plate drawing todo caution bump volts beanie dial'.split()                 # the upper four rows
COLOURS = '''aqua mint navy rub ivory red berry orange
tang gold steel copper violet plum yellow deep
wood rope snow white ice frost sky stitch
inside arc spark warm leather water cobalt cheek'''.split()                         # the lower four rows
NAMES = SIGNS + COLOURS
GLOW = {'arc', 'spark', 'warm'}


def cell(name):
    """column, row from the top, and how many cells wide"""
    if name in SIGNS: i = SIGNS.index(name); return i % 4 * 2, i // 4 * 2, 2
    i = COLOURS.index(name); return i % 8, 4 + i // 8, 1
