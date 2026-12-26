# Three hats for the water tank, won at the airport

![The three on the healthy and on the badly hurt tank, and their icons](renders/hats.jpg)

| Hat | What you see | How you win it, in one round | Size, W × D × H in m | Triangles |
|---|---|---|---|---:|
| `CaptainCap` | More gold than any captain needs, and a tassel from a curtain | Burst 12 of Flight 9's suitcases | 16.2 × 17.6 × 10.3 | 4,886 |
| `Windsock` | A whole one from beside the runway, mended once | Startle 40 pigeons | 19.1 × 15.3 × 15.2 | 3,926 |
| `ControlTower` | Two sleepy blinds, a mug, and a pigeon on the roof | Send 150 surfers back on the belts | 13.5 × 13.4 × 18.0 | 4,056 |

They work like the [first nine](../../tank-hats/README.md) and use the same three places on the tank. `Hat_Bounce` is the same hop. The radar turns twice in it, and the windsock and the tassel wag. All three share one 512 picture. The amounts are rows in `data/tank_hats.csv`.

## Fit

Measured with the same check as the first nine. On the healthy tank they touch nothing but the pipe they sit on: not the duck, the wave or the goggles. Slipped over the eye, they turn freely from −75° to +25°. There the cap and the tower press into the lifebuoy, like four of the first nine, the windsock a little.

The windsock is the widest of all hats. It hangs outwards, away from the tank.

## Make it again

```sh
blender -b --factory-startup -P build.py    # the .blend, the .glb and the picture
python tank.py fit                          # the table
python tank.py icons                        # icons/, 512 x 512
python tank.py pair                         # pictures on the tank, into work/
```
