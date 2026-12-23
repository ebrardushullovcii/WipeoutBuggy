"""Which paint sits where on the 8 x 8 map. Shared by paint.py and the mesh kit.

The wheel takes the 4 x 4 spaces at the top left, the sash four spaces in a row below it. Those are marked with a dash.
"""
NAMES = '''
wheel - - - violet pink gold ivory
- - - - navy teal orange red
- - - - yellow steel brass wood
- - - - dark glove black mouth
sash - - - eel eelhead lip fin
eyewhite iris tooth goldtooth blond sequin satin copper
plumepink plumewhite plumeviolet stripe bulb spiral hub toast
applause scream prize wetfloor mat real backsign socket
'''.split()
GRID = 8
GLOW = {'bulb'}
