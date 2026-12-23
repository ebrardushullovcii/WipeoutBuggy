"""Makes the whole crowd picture with each new face, through the game's own snippet (faces.hlsl). Only for pictures and checks, the game doesn't need these. python swap.py [coast|desert]"""
import os, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(HERE, '../work'); os.makedirs(W, exist_ok=True); where = sys.argv[1] if len(sys.argv) > 1 else 'coast'
B = Image.open(os.path.join(HERE, dict(coast='../../crowd/source/maps/surfer-crowd-color.png', desert='../../crowd-desert/source/maps/surfer-desert-color.png')[where])).convert('RGB')
open(W + '/base.rgb', 'wb').write(B.tobytes()); open(W + '/faces.rgb', 'wb').write(Image.open(os.path.join(HERE, '../maps/surfer-faces.png')).convert('RGB').tobytes())
subprocess.run(['c++', '-std=c++17', '-O2', '-w', '-o', W + '/try', os.path.join(HERE, 'try.cpp')], check=True); b = np.asarray(B)
for f in range(4):
    subprocess.run([W + '/try', W + '/base.rgb', W + '/faces.rgb', str(f), W + '/out.rgb', W + '/much.gray'], check=True); o = np.fromfile(W + '/out.rgb', np.uint8).reshape(4096, 4096, 3)
    if f == 0: assert (o == b).all(); print('face 0 leaves every pixel alone'); continue
    Image.fromarray(o).resize((2048, 2048), Image.Resampling.LANCZOS).save(W + '/%s-%d.png' % (where, f))
    if f == 1: Image.fromarray(np.fromfile(W + '/much.gray', np.uint8).reshape(4096, 4096)).resize((1024, 1024), Image.Resampling.BOX).save(W + '/mask.png')      # where the ice colour stays thin
B.resize((2048, 2048), Image.Resampling.LANCZOS).save(W + '/%s-0.png' % where)
for n in ('base.rgb', 'faces.rgb', 'out.rgb', 'much.gray'): os.unlink(W + '/' + n)
