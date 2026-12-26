# Three tank hats from the moon

![Moon boot, tinfoil hat and goldfish bowl](renders/hats.jpg)

Built for the places, the clip and the size of the [first nine](../../tank-hats/README.md). One unit is one metre, Z is up, the front is −Y, the origin is where the hat touches the rim.

| Hat | What you see | How you win it | Triangles |
|---|---|---|---:|
| `Hat_MoonBoot` | Only the left one, upside down. Somebody stepped in chewing gum. ONE GIANT LEFT | Drive over the edge of the moon ten times in one round | 5,848 |
| `Hat_TinfoilHat` | Two forks and a coat hanger for reception, and a note: THEY ARE CHEESE | Beat 10 surfers while they float because the lever is on WHY | 3,759 |
| `Hat_FishBowl` | King Kelvin's goldfish has been elected. The sign says MAYOR | Beat the Surfer king on the moon | 4,386 |

All three share one picture, `source/moon-hats.png`, 1024 × 1024. The bowl has a see-through paint on top, so it costs one more draw call while the tank wears it. `_LOD1` and `_LOD2` are in the .blend, the game takes the full ones.

## Checked

`source/fit.py` runs the test of the first nine against the finished tank: nothing touches the pipe, the wave, the duck or the goggles, and every hat can turn with the face from −75° to +25°. The bowl rests on the lifebuoy a little when the tank is hurt.

**Not checked:** how they look in the game, above all the glass.

## Rebuild

```sh
python source/build.py          # Blender 5.3 as a Python module
python source/fit.py
python source/icon.py           # writes the icons into art/tank-hats/icons
blender -b --factory-startup -P ../../../Game/Tools/export_pieces.py -- ../.. --beside Moon
```

The list is `Game/Tools/pieces/Moon.py`, the goals are counted in `MoonTrick.cpp` and stand in `data/tank_hats.csv`.
