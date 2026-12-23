"""Which paint sits where. Shared by paint.py and the mesh kit.

Norbert_Paint (4096) has 8 x 8 tiles for surfaces and small signs. Norbert_Signs (4096) has everything you read or see from close by:
twelve long signs of 2048 x 341, his spotted skin, and four square pictures.
"""
NAMES = '''
slate slatedark tusk cream navy orange green greendark
white teal steel gold wood rub concrete stone
road kerb yellow blue red mouth tongue belly
paper iron rust leaf soil canvas brolly dirt
grass plate askme guide tickets chevron nine resting
stopword cloth lens dark tire amber redlight lamp
sky flounder fishorange fishteal fishyellow check white2 paint
bark hazard seat rail
'''.split()
GRID = 8
GLOW = {'amber', 'redlight', 'lamp', 'stopword'}
GLASS = 100                 # no tile: see-through, a material of its own

# name: x0, y0, x1, y1 on Norbert_Signs, in pixels from the top left
STRIPS = 'water tank toilet parking shortcut beach still mum here wide rush left'.split()
SIGNS = {n: (i % 2 * 2048, i // 2 * 341, i % 2 * 2048 + 2048, i // 2 * 341 + 341) for i, n in enumerate(STRIPS)}
SIGNS.update(hide_body=(0, 2048, 2048, 3272), hide_head=(0, 3276, 2048, 4096), timetable=(2048, 2048, 3072, 3072), chart=(3072, 2048, 4096, 3072), postcards=(2048, 3072, 3072, 4096), clock=(3072, 3072, 4096, 4096))
SIGN = {n: 200 + i for i, n in enumerate(SIGNS)}
