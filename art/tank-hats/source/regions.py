"""Where each paint sits on the 2048 picture: name -> x, y, width, height in pixels, y down. Used by paint.py and kit.py."""
R = {
    'straw': (0, 0, 512, 384), 'straw_under': (0, 384, 512, 128), 'ribbon': (512, 0, 256, 128), 'petal': (512, 128, 128, 128), 'leaf': (640, 128, 128, 128),
    'tag': (768, 0, 384, 256), 'waffle': (512, 256, 512, 256), 'berry': (1152, 0, 384, 256), 'vanilla': (1536, 0, 256, 256), 'flag': (1792, 0, 256, 176),
    'under': (1024, 256, 512, 128), 'wafer': (1024, 384, 512, 128), 'pick': (1792, 176, 256, 80), 'plaster': (1536, 256, 256, 128), 'tape': (1536, 384, 256, 128), 'net': (1792, 256, 256, 256),
    'cheese': (0, 512, 512, 512), 'hole': (512, 512, 256, 256), 'bite': (768, 512, 256, 256), 'cheese_under': (512, 768, 512, 256),
    'cactus': (1024, 512, 256, 512), 'cactus_small': (1280, 512, 256, 512), 'fin': (1536, 512, 512, 512),
    'leather': (0, 1024, 512, 384), 'leather_under': (512, 1024, 512, 256), 'band': (512, 1280, 512, 128), 'elastic': (1024, 1024, 512, 128),
    'hard': (0, 1408, 512, 384), 'hard_in': (512, 1408, 512, 256), 'failed': (1024, 1152, 512, 320),
    'cap': (1536, 1024, 512, 512), 'ruffle': (1536, 1536, 512, 160), 'cap_in': (1536, 1696, 512, 96),
    'gold': (1024, 1472, 256, 320), 'velvet': (1280, 1472, 256, 320), 'gold_band': (512, 1664, 512, 128),
}
# single colours with a soft gradient, dark at the bottom of a part and light at its top
SWATCH = {'gem': '12c7bd', 'rubber': 'ee4a1d', 'foam': 'f4fbff', 'navy': '1b2f42', 'cherry': 'd3142c', 'stem': '3f8f3a', 'steel': 'a9bcc4', 'gold2': 'f58a10',
          'yellow': 'ffd02e', 'blue': '2f8cf0', 'pink': 'ff5f9e', 'cream': 'fff1cc', 'string': 'e8c890', 'spine': 'fff6d8', 'mint': '63cdbb', 'orange': 'ff8a1f'}
for _i, _n in enumerate(SWATCH):
    R[_n] = (_i * 128, 1920, 128, 128)
