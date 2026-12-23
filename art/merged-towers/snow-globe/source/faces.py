"""The new faces of the surfers (art/surfers/faces), put into the crowd's picture the way faces.hlsl does it in the game.

python faces.py     -> maps/SnowGlobe_Frozen.png for the three regulars in the globe, and work/crowd-screaming.png and -dizzy.png, only for pictures
"""
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
ART = os.path.dirname(os.path.dirname(HOME))
CROWD, FACES = ART + '/surfers/crowd/source/maps/surfer-crowd-color.png', ART + '/surfers/faces/maps/surfer-faces.png'
FROZEN, SCREAMING, DIZZY = 1, 2, 3
ICE, BODY, FACE = (.10, .50, .92), .56, .26                      # bluer than the game's ice, or they'd vanish in the snow behind the milky glass


def swap(face, size):
    """The crowd's picture with one of the new faces on all six, and how much of every point is a new face."""
    base, tiles, k = Image.open(CROWD).convert('RGB').resize((size, size), Image.LANCZOS), Image.open(FACES).convert('RGB'), size / 4096
    much = np.zeros((size, size), np.float32)
    for who in range(6):
        corner, big = ((0, 0), 2) if who == 0 else ((2048, 1024 * (who - 1)) if who < 5 else (0, 2048), 1)
        box = [round(k * v) for v in (corner[0] + (528 if big == 2 else 352), corner[1] + (384 if big == 2 else 256))]
        w, h = round(k * (480 if big == 2 else 320)), round(k * (384 if big == 2 else 256))
        x, y = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h)
        edge = np.clip(np.minimum(np.minimum(x, 1 - x), y) * 14, 0, 1)
        mouth = tiles.crop((320 * who, 256 * (face - 1), 320 * who + 320, 256 * face)).resize((w, h), Image.LANCZOS)
        base.paste(mouth, tuple(box), Image.fromarray(np.uint8(edge * 255)))
        much[box[1]:box[1] + h, box[0]:box[0] + w] = np.clip(2 - 2 * ((x * 2 - 1) ** 4 + (y * 2 - 1) ** 4), 0, 1)
        n = who + (face - 1) * 6
        side, at = round(k * 256 * big), [round(k * (c + 512 * big - (256 if big == 2 else -256))) for c in corner]
        eye = tiles.crop((128 * (n % 16) + 4, 768 + 128 * (n // 16) + 4, 128 * (n % 16) + 124, 768 + 128 * (n // 16) + 124)).resize((side, side), Image.LANCZOS)
        base.paste(eye, tuple(at))
        much[at[1]:at[1] + side, at[0]:at[0] + side] = 1
    return base, much


if __name__ == '__main__':
    os.makedirs(HOME + '/work', exist_ok=True)
    for name, face in (('screaming', SCREAMING), ('dizzy', DIZZY)): swap(face, 2048)[0].save(HOME + '/work/crowd-%s.png' % name)
    colour, much = swap(FROZEN, 1024)
    c = (np.asarray(colour, np.float32) / 255) ** 2.2
    ice = (BODY + (FACE - BODY) * much)[..., None]
    c = c * (1 - ice) + np.array(ICE, np.float32) * ice
    Image.fromarray(np.uint8(np.clip(c, 0, 1) ** (1 / 2.2) * 255 + .5)).save(HERE + '/maps/SnowGlobe_Frozen.png')
    print('OUT faces')
