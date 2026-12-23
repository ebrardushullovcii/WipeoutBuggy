"""Models the animals and writes the .blend files next to the README. All of them, or those named.

  blender -b --factory-startup --python-exit-code 1 -P source/build.py -- Vulture Heron"""
import sys, importlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kit import start, material, finish
ALL = ('Vulture', 'Tumbleweed', 'Heron', 'Beaver')

if __name__ == '__main__':
    for name in [a for a in sys.argv[1:] if a in ALL] or ALL:
        mod = importlib.import_module(name.lower())
        scene = start(name)
        rig = mod.build(scene, material())
        finish(scene, HERE.parent / (name + '.blend'), rig)
