# Three hats for the water tank, won on the cruise ship

![Their icons, and the three on the healthy and on the badly hurt tank](renders/hats.jpg)

| Hat | What you see | How you win it, in one round | Size, W × D × H in m | Triangles |
|---|---|---|---|---:|
| `CocktailGlass` | A cocktail, upside down. Nothing has run out | Crack the Ice Cube with your car before its time is up | 13.6 × 13.2 × 19.6 | 2,164 |
| `Cloche` | A silver dome. Today's special looks out from under it | Beat the kite captain on the cruise ship | 15.5 × 18.4 × 11.9 | 3,844 |
| `SleepyPenguin` | A penguin on holiday, asleep in his swimming ring. The eyes are painted on the mask | Make 30 penguins slide | 17.6 × 20.5 × 7.8 | 5,138 |

They work like the [first nine](../../tank-hats/README.md) and use the same three places on the tank. `Hat_Bounce` is the same hop. The paper umbrella turns once in it, the lobster lifts his dome, and the penguin lifts his head and goes on snoring. All three share one 512 picture. The amounts are rows in `data/tank_hats.csv`.

## Fit

Measured with the same check as the first nine. On the healthy tank they touch nothing but the pipe they sit on. Slipped over the eye they turn freely from −75° to +30°, the glass from −80° to +35°. There the dome and the penguin press into the lifebuoy, like four of the first nine.

## Make it again

```sh
python build.py             # Blender as a Python module. Writes the .blend, the .glb and the picture
python tank.py fit          # the table
python tank.py icons        # icons/, 512 x 512
python tank.py pair         # pictures on the tank, into work/. Needs a graphics driver
```
