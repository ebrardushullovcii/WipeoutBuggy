"""Which paint sits where on the slide's own 5 x 5 map. Shared by paint.py and build.py."""
NAMES = '''purple lime cream orange navy
gold steel porcelain inside tongue
ruler numbers tall toilet you
floaty velvet glove rubber teal
wood red white yellow mask'''.split()
GRID = 5
GLOW = set()
# the five numbers on the ruler, three across and two down: 5, 10, 15, 20, 25
CELL = lambda k: ((k % 3) / 3, 1 - (k // 3 + 1) / 2, (k % 3 + 1) / 3, 1 - (k // 3) / 2)
