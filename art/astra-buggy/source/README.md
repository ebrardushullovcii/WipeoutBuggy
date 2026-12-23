# Sunskipper 05

The Blender scene and GLB are self-contained. Only the scene includes the beach. The vehicle faces local −Y in Blender, with wheel spin about X and steering about Z. Each brake caliper shares its wheel’s pivot and follows steering without spin.

For an optional rebuild, run the following in this source directory on macOS with Blender 5.3, NumPy, Pillow and the system supplemental fonts. These commands write a fresh set of files here.

```sh
mkdir -p maps renders
python3 paint.py
python3 texture.py
VERIFY=1 SAVE=1 VIEWS='' blender -b --factory-startup -t 4 --python-exit-code 1 --python build.py
blender -b buggy.blend -t 2 --python-exit-code 1 --python check.py
blender -b buggy.blend -t 4 --python-exit-code 1 --python render.py
```
