"""Which paint sits where on the 7 x 7 map. Shared by paint.py and the kit of the lifeguard tower."""
NAMES = '''
pink aqua yellow cream navy teal orange
red gold steel white dark rub wood
foam shade sponge scour glove cuff cap
towel porcelain hair eyelid cloth_pink cloth_aqua cloth_white
cloth_yellow bulb go wait lens tile hazard
menu wax thanks wet scrub shampoo lane
free check soap brass chrome
'''.split()
GRID = 7                 # two spaces are still free
GLOW = {'bulb', 'go', 'wait'}
