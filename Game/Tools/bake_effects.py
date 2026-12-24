"""Copies the picture strips of art/effects to ArtCache/effects as TGA. Run by Import-Art.ps1.   python bake_effects.py <ArtCache> <art>

The strips hold numbers and not colors: some pixels have no shape but still glow. Unreal's PNG import may paint over whatever sits under a fully
see-through pixel, with the color next to it, and then lightning gets stripes. It leaves TGA files as they are."""
import glob, os, shutil, sys
from PIL import Image

cache, art = sys.argv[1:3]; out = os.path.join(cache, 'effects')
shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
files = sorted(glob.glob(os.path.join(art, 'effects', '*', 'strips', '*.png')))
if not files: sys.exit('No strips in ' + os.path.join(art, 'effects'))
for f in files: Image.open(f).convert('RGBA').save(os.path.join(out, os.path.splitext(os.path.basename(f))[0] + '.tga'))
print(len(files), 'strips')
