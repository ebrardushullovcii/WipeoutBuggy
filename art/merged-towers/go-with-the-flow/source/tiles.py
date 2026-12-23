"""Which paint sits where on the spa's own 2048 px map. Shared by paint.py and the kit. Pixels from the top left corner."""
SIZE = 2048
NAMES = '''bamboo bambooend bamboodark stone stonedark cedar cedardark towel
towelblue cucumber cucumberskin water petal lotus leaf gold
steel wax flame purple cream navy rope moss
cushion walnut coral rub white duck orange dialglow
steam boardred boardteal boardstripe pebble foam ringpink handwood'''.split()
REG = {n: (i % 8 * 256, i // 8 * 256, 256, 256) for i, n in enumerate(NAMES)}
PICTURES = ['letgo', 'quiet', 'boards', 'menu', 'his', 'volume']      # signs, 682 x 384 px
REG.update({n: (i % 3 * 682, 1280 + i // 3 * 384, 682, 384) for i, n in enumerate(PICTURES)})
ALL = NAMES + PICTURES
GLOW = {'flame', 'dialglow'}
SHEETS = []
