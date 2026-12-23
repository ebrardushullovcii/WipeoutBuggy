"""Which paint sits where on the 6 x 6 map. Shared by paint.py and the kit of the lifeguard tower."""
NAMES = '''
red ivory gold navy teal orange
wood steel snow ice sand berry
blue leaf leafdark trunk yellow water
stripe wind pink rub white knit
wish_a wish_b tag shake side small
eye bulb frost rope drum bottom
'''.split()
GRID = 6
GLOW = {'bulb'}
# four small signs share one tile: left, bottom, right, top
SMALL = {'travel': (0, .5, 1, 1), 'key': (0, 0, .5, .5), 'price': (.5, 0, 1, .5)}
