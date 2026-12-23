"""Atlas layout of the ice pop, in units of 4096 x 4096, origin top left. R maps a name to (x, y, w, h). The finished maps are 2048."""

# Swatches. name: (bottom colour, top colour, roughness, metallic)
SW = {
    'frost': ('bfe6f2', 'ffffff', .55, 0), 'ice': ('58c4e4', 'd8f8ff', .10, 0), 'icedk': ('2a94bf', '7fd6ee', .12, 0), 'wood': ('c98a48', 'f6cf8c', .60, 0), 'woodlt': ('e3b069', 'ffe2a8', .60, 0),
}
FLAVOURS = ('Tropical', 'Melon', 'Lagoon')
R = {name: (i * 128, 0, 128, 192) for i, name in enumerate(SW)}
for i in range(3):
    R['pop%d' % i] = (i * 1300, 208, 1300, 2176)          # the outside, seen from the front. All flavours lie side by side, so one step to the right is the next flavour
    R['cut%d' % i] = (i * 1300, 2400, 1300, 1024)         # the inside, for the bite and the broken edges
R['stick'] = (0, 3440, 2048, 320)                         # lying down, foot of the stick on the left
R['stickb'] = (2048, 3440, 2048, 320)
