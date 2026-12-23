# Wipeout Buggy · Icons

![All icons, old and new](overview.png)

26 icons, 512 × 512 PNG, transparent, with the same light, camera and navy and white edge as the 16 in `weapons-and-items/icons`. All original, built in Blender from code or rendered from our own models.

**The rule that keeps rows apart:** weapons have eyes. Effects are things with a gag and never do. Garage parts are the buggy's real parts, each tested by the rubber duck from its hood.

| Effect | What you see |
|---|---|
| Longer lasting | An hourglass that can't run out, because a clothespin holds its neck shut |
| Bounce | A flip-flop with far too much suspension |
| Critical hits | Hit so hard that the dentures left without their owner |
| Lucky | Three lucky leaves and one of cardboard and crayon, held on by plasters |
| Magnet | A surfer who dived into dry sand. Red legs and steel boots make the horseshoe, XP stars stick to it |
| Big tank | A fuel can served as a cocktail |
| Armor | One surfer tried. The shield remembers the shape |
| Chain reaction | Barbecue sausages on a fuse. One goes off, they all go off |
| Last stand | The health ring from the driving screen, half eaten and flexing |

| Others | What you see | Name in `screens/img/icons` |
|---|---|---|
| `kite-surfer` | The manta ray kite from below | `enemy-flyer` |
| `car-hunter` | The goose charging at you, knight on top | `enemy-hunter` |
| `crowd-carrier` | The coat, the mustache and the kids looking out | `enemy-carrier` |
| `small-surfer` | Grinning under their own board | `enemy-small` |
| `surf-van`, `board-giant` | The van's grumpy face, and Tiny behind the NOPE board | `enemy-boss-van`, `enemy-boss` |
| `part-engine`, `-suspension`, `-tires`, `-armor` | Flaming motor, shock, tire, and the nose with a knight's visor. The duck wears a saucepan | same |
| `surfer`, `tower-breaker` | Heads of the two original models | `enemy-surfer`, `enemy-breaker` |
| `nana-nitro`, `captain-crumbs`, `big-tuna`, `dj-coconut` | The four finished drivers, cut at the collar | `driver-…` |
| `motorcycle` | Scorchfin 77 | `car-motorcycle` |

**The surfer's mouth.** On the model his painted teeth touch his nose, which reads as a white band. `mouth()` in `source/cast.py` heals the skin and paints the mouth lower, with a lip line and clear skin above it. It only does this in memory. The model in `surfers` still has the old mouth, so the game needs the same fix there.

## Tower pictures

![All 48 tiers, large and in a board tile](towers-overview.png)

`source/towers.py` renders all 48 tiers and the 4 plain towers from the tower models with one camera, one light and one scale. For every tier it also renders only the parts that tier adds. `source/towers_finish.py` puts both together for the upgrade board and Unreal. Sizes and rules are in `screens/README.md` under Building.

## Make them again

Needs Blender 5.3.1 and Python with Pillow and NumPy. A picture takes about a second. The sibling folders are only read.

```sh
cd source
zsh run.sh effects.py            # or cast.py, parts.py, towers.py (RESUME=1 continues after a stop). ONLY="lucky magnet" for some, PX=360 SPP=8 for a quick look
python finish.py                 # trims, grades and adds the edge -> ../<name>.png
python look.py /tmp/look.png lucky magnet   # 300 px on teal, 58 px on navy and grass, also in gray
python to_screens.py             # copies all finished icons of the repo into the screens at 256 px
python overview.py
```

`run.sh` waits while two Blenders are already running. On Windows run `blender -b --factory-startup -t 3 -P effects.py` directly. It then renders on the CPU. Raw pictures go to `work/`, which git ignores.
