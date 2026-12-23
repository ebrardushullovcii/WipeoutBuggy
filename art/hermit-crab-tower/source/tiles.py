"""Which paint sits where on the 8 x 8 map. Shared by paint.py and kit.py."""
NAMES = '''shell shelldark belly mint mintdark cream white navy
orange teal brass steel iron rub wood woodmint
woodcream woodgrey rope brick stucco roof hedge water
cardboard cardedge tape blanket cloth awning carpet earth
coal glow window curtain bulb mouth tongue iris
black red yellow pink sand chrome pooltile concrete
shoe sole plate back5 mat novac sheet hotel
moved thisup stamp1 stamp2 fragile sold chart address'''.split()
GRID = 8
GLOW = {'coal', 'glow', 'bulb'}
assert len(NAMES) == GRID * GRID
