# The colour map of both evolutions, 2048 x 2048. Static Cling and Hall of Mirrors share it.
# OLD6 and OLD5 are copied pixel by pixel from the maps of the lightning link and the laser headlights, so old and new parts match.
OLD6 = ('cream', 'white', 'navy', 'ink', 'orange', 'yellow', 'red', 'coral', 'teal', 'mint', 'aqua', 'blue', 'gold', 'brass', 'steel', 'chrome',
        'wood', 'wooddk', 'fur', 'furdk', 'furlt', 'nose', 'pink', 'tooth', 'ball1', 'ball2', 'ball3', 'ball4', 'bolt', 'halo', 'glass', 'violet', 'mouth')
OLD5 = ('ant', 'antdk', 'antlt', 'scorch', 'glowgold', 'lasercore')
NEW = {  # name: (bottom colour, top colour, roughness, metallic)
    'peg': ('b9783a', 'f0c488', .55, 0), 'pegdk': ('7d4a20', 'b57a40', .6, 0),
    'ray1': ('f00020', 'ff2a3c', .2, 0), 'ray2': ('ff5a00', 'ff8410', .2, 0), 'ray3': ('ffb400', 'ffd81c', .2, 0),
    'ray4': ('00a01c', '2ad83c', .2, 0), 'ray5': ('0050f0', '1a8cff', .2, 0), 'ray6': ('7a00f0', 'b03cff', .2, 0),
}
R = {k: (i % 16 * 128, i // 16 * 192, 128, 192) for i, k in enumerate(OLD6 + OLD5 + tuple(NEW))}
ART6 = {'cateye': (0, 576, 320, 320), 'furry': (0, 896, 512, 256)}
ART5 = {'eyemad': (320, 576, 320, 320), 'five': (640, 576, 320, 320), 'plaster': (1280, 576, 320, 160)}
R.update(ART6); R.update(ART5)
R.update({
    'sock': (1600, 576, 256, 320), 'pocket': (960, 576, 320, 320),
    'tumble': (512, 896, 512, 352), 'tiny': (1024, 896, 512, 256),
    'thin': (0, 1280, 512, 640), 'wide': (512, 1280, 512, 640), 'cameo': (1024, 1280, 512, 640),
})
