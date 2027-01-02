# The icons of Road Trip's own weapons

The weapons and merges only Road Trip has are made of things the game already has, so their icons are too: the same models, with toon eyes on everything that has none, in the light and the sticker edge of every other icon.

| File | What it is |
| --- | --- |
| `icons/` | 512 px each. The 256 px copies the game imports are in `art/screens/img/icons`. |
| `source/stage.py` | The table: light, camera, eyes, telephone cords and how a model gets onto it. |
| `source/icons.py` | The ten weapons. `python icons.py [name ...]` with Blender's Python, about a minute for all. |
| `source/merges.py` | The twelve merges, the same way. |
| `source/finish.py` | Edges, and the gold seal behind a merge. Needs Pillow and NumPy. |

`PX=300 SPP=8` in front of the first two shows in seconds how something looks. The raw pictures land in `work/`, which Git ignores.
