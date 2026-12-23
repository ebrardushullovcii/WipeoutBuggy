"""Where everything sits on the shared 4096 picture, in pixels from the top left. The approved surfer keeps his own 2048 picture, untouched, in the top left corner."""
SIZE = 4096
NEW = ['coco', 'finn', 'luna', 'bo', 'june']; LOOKS = ['kip'] + NEW
TILE = dict(zip(NEW, [(2048, 0), (2048, 1024), (2048, 2048), (2048, 3072), (0, 2048)]))      # 0,3072 is free for a seventh look
RECT = {'face': (0, 0, 1024, 512), 'torso': (0, 512, 512, 256), 'bottom': (512, 512, 512, 256), 'arm': (0, 768, 256, 256), 'skin': (256, 768, 256, 256), 'hair': (512, 768, 256, 256), 'eye': (768, 768, 256, 256), 'deck': (1024, 0, 512, 1024), 'hat': (1536, 0, 512, 512)}
SWATCH = ['blush', 'brow', 'lash', 'white', 'root', 'gloss', 'trim', 'trim2', 'sole', 'strap', 'rail', 'fin', 'metal', 'band', 'flower', 'dark']
for i, k in enumerate(SWATCH): RECT[k] = (1536 + 128 * (i % 4), 512 + 128 * (i // 4), 128, 128)
ROUGH = {'face': .52, 'skin': .49, 'arm': .55, 'torso': .6, 'bottom': .66, 'hair': .38, 'eye': .23, 'white': .28, 'deck': .31, 'hat': .7, 'root': .45, 'gloss': .4, 'brow': .5, 'lash': .5, 'metal': .3, 'rail': .4, 'fin': .5, 'sole': .63}
PAD = 8


def uv(look, key, u, v):
    """0-1 picture coordinate to the shared picture. v counts upwards."""
    X, Y = TILE[look]; x, y, w, h = RECT[key]; return (X + x + PAD + u * (w - 2 * PAD)) / SIZE, 1 - (Y + y + PAD + (1 - v) * (h - 2 * PAD)) / SIZE
