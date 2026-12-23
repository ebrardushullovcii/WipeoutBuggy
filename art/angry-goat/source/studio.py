"""Large pictures of the goat on his own, on a plain background: python studio.py [name ...] [px] -> work/studio-<name>.png

LOD=1 or 2 shows the lighter versions. SPP sets the samples. Floor, light and camera are the ones of the road items, so the goat can be compared with Grandpa.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
__file__ = os.path.join(HERE, 'kit.py')
exec(open(__file__, encoding='utf8').read())
G = ('Goat_Mesh', 'Goat_Towel')
# name: file, meshes, clip, frame, azimuth, height, target (None: middle of the piece), size of the view in metres (None: all of it)
VIEWS = {
    'goat': ('angry-goat', G, 'Goat_Mad', 1, 30, 8, None, None),
    'goat-back': ('angry-goat', G, 'Goat_Run', 4, 190, 14, None, None),
    'goat-face': ('angry-goat', G, 'Goat_Mad', 24, 24, 3, (.10, -1.05, 1.62), 2.1),
    'goat-side': ('angry-goat', G, 'Goat_Run', 6, -82, 5, None, None),
    'goat-towel': ('angry-goat', G, 'Goat_Run', 6, 70, 6, None, None),
    'goat-butt': ('angry-goat', G, 'Goat_Butt', 6, -48, 7, None, None),
    'goat-hold': ('angry-goat', G, 'Goat_Hold', 14, 24, 6, None, None),
    'goat-fly': ('angry-goat', G, 'Goat_Fly', 20, -56, 4, None, None),
    'goat-shake': ('angry-goat', G, 'Goat_Land', 10, 16, 8, None, None),
    'goat-leave': ('angry-goat', G + ('Goat_Thread',), 'Goat_Leave', 20, 28, 8, None, None),
}
text = open(os.path.join(ART, 'road-items', 'source', 'studio.py'), encoding='utf8').read()
text = text[text.index("LOD = '_LOD'"):]
a, z = text.index("BAGS, GRAN ="), text.index('def studio():')
exec(text[:a] + text[z:])
