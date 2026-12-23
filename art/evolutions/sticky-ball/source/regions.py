"""Atlas layout of Sticky Ball, origin top left. Counted on a sheet of 4096 x 4096 like the other weapons and saved at 2048 x 2048.

R maps a name to (x, y, w, h). The first rows hold flat paint swatches, the rest is hand-drawn art.
"""
MAPS = 'StickyBall'

# Swatches. name: (bottom colour, top colour, roughness, metallic)
SW = {
    'gum': ('ea2f80', 'ff5fa8', .18, 0), 'gumlt': ('ff62ab', 'ff9ccb', .18, 0), 'gumdk': ('b81860', 'e23384', .22, 0), 'berry': ('8a1248', 'c02a6c', .28, 0),
    'cream': ('e6cfa2', 'fff4d8', .45, 0), 'white': ('dfe6e6', 'ffffff', .35, 0), 'navy': ('0b1b30', '1c3a58', .38, 0), 'goo': ('f0408e', 'ff6fb2', .34, 0),
}
R = {name: (i * 256, 0, 256, 384) for i, name in enumerate(SW)}
R['ball'] = (0, 384, 4096, 2048)          # the whole ball, unrolled: u once round with the face in the middle, v from pole to pole
R['rag'] = (0, 2432, 1664, 1664)          # what's left of the face after the burst
