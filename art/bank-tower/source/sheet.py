"""Where everything sits on the one color map (4096 px). Shared by paint.py and kit.py. x, y, w, h in pixels from the top left."""
SIZE = 4096
TILES = {
    'shellout': (0, 0, 1024, 1024), 'pearl': (1024, 0, 1024, 1024), 'goldout': (2048, 0, 1024, 1024),
    'contract': (3072, 0, 512, 1024), 'windows': (3584, 0, 512, 1024),
    'frieze': (0, 1024, 2048, 256), 'easy': (2048, 1024, 1024, 512), 'plate': (3072, 1024, 512, 512), 'hours': (3584, 1024, 512, 512),
    'coupon': (0, 1280, 512, 256), 'next': (512, 1280, 512, 256), 'serving': (1024, 1280, 512, 256), 'closed': (1536, 1280, 512, 256),
    'card': (0, 1536, 512, 768), 'reception': (512, 1536, 1024, 256), 'takeover': (1536, 1536, 1024, 256), 'sale': (2560, 1536, 512, 256), 'repo': (3072, 1536, 512, 256), 'please': (3584, 1536, 512, 256),
    'atm': (512, 1792, 512, 512), 'iris': (1024, 1792, 512, 512), 'bill': (1536, 1792, 512, 512), 'dial': (2048, 1792, 512, 512),
    'sharkeye': (2560, 1792, 512, 512), 'keys': (3072, 1792, 512, 512), 'clock': (3584, 1792, 512, 512),
}
ROWS = ['marble black navy teal orange red gold brass', 'steel iron ivory stone glove pinstripe shark belly', 'rose cream xp xplight paper carpet wood skin']
for r, row in enumerate(ROWS):
    for i, n in enumerate(row.split()):
        TILES[n] = (i * 512, 2304 + r * 512, 512, 512)
for i, n in enumerate('rub mouth green gum coin glow neonr neont dark boardA boardB denim fishstripe leaf satin glassy'.split()):
    TILES[n] = (i * 256, 3840, 256, 256)
NAMES = list(TILES)
