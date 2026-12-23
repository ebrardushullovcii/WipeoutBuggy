# Riptide 01

The Blender and GLB files contain the game tower only. Both textures are embedded. Keep the node hierarchy when importing and preserve the local axes.

In Blender the dock is at world origin, the carriage rotates around Z at 8.41 m and the barrel around X at 12.02 m. The resting muzzle faces −Y. For elevation use −18° to +26° of local X rotation. Positive rotation points down. The muzzle rim is 5.854 m forward of the axle. The static water bead is part of the nozzle. The firing stream and crowd appear only in the staged shot.

## Rebuild

Run these commands from this source directory on the original Mac. The paint maps are already here. Regenerating them with paint.py requires Python, NumPy, Pillow and the macOS supplemental fonts.

```sh
blender -b -t 5 -P build.py -- save
blender -b -t 3 -P clearance.py
blender -b ../water-cannon.blend -t 3 -P verify.py
```

The shots read the adjacent hero-buggy and surfers folders without modifying them. Use these separate invocations so the scenery matches each camera.

```sh
./render 100 28 hero,top renders
./render 100 32 detail renders
./render 100 32 action renders
```
