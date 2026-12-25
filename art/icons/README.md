# Wipeout Buggy · Icons

![All icons, old and new](overview.jpg)

64 icons, 512 × 512 PNG, transparent, with the same light, camera and navy and white edge as the 16 in `weapons-and-items/icons`. All original, built in Blender from code or rendered from our own models.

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
| Wet socks | Two soaked socks on one clothespin, and a puddle deep enough to need a life ring |
| Grudge | A notepad full of tally marks. The pencil was snapped in anger and patched up again |
| Show-off | A proud trophy, and in it the score: 6.5 |
| Snacks | A hot dog with a wrench for a fork |
| Cactus hug | A cactus with open arms, in a pot that says HUGS. The last one who believed it left a plaster |

| Others | What you see | Name in `screens/img/icons` |
|---|---|---|
| `kite-surfer` | The manta ray kite from below | `enemy-flyer` |
| `car-hunter` | The goose charging at you, knight on top | `enemy-hunter` |
| `crowd-carrier` | The coat, the mustache and the kids looking out | `enemy-carrier` |
| `small-surfer` | Grinning under their own board | `enemy-small` |
| `surf-van`, `board-giant` | The van's grumpy face, and Tiny behind the NOPE board | `enemy-boss-van`, `enemy-boss` |
| `part-engine`, `-suspension`, `-tires`, `-armor` | Flaming motor, shock, tire, and the nose with a knight's visor. The duck wears a saucepan | same |
| `surfer`, `tower-breaker` | Heads of the two approved models | `enemy-surfer`, `enemy-breaker` |
| `nana-nitro`, `captain-crumbs`, `big-tuna`, `dj-coconut`, `pinchy`, `professor-puddle`, `tina-torque`, `lucky-lou`, `sir-floats`, `kevin-the-intern` | All ten drivers, cut at the collar | `driver-…` |
| `…-worried` | The same driver when the car is nearly wrecked. Same place and size, so the two swap without a jump | `driver-…-worried` |
| `repair` | The wrench sign over the tank's garage, drawn in code by `source/repair.py` | same |
| `…-small`, `…-small-worried` | Only the face, for everything below 150 px. For ten drivers: the five with a wide sticker, and the five of the cars that are at home somewhere | `driver-…-small` |
| `motorcycle`, `monster-truck`, `tow-truck`, `ice-cream-truck` | Scorchfin 77, Cannonball, Fetch and Sundae Driver | `car-…` |
| `lawnmower`, `bumper-car`, `swan-boat`, `dragster`, `stretch-limo` | The five newest cars | `car-…` |
| `kite-captain`, `shark-rider`, `surfer-king` | Captain Gorgeous with his mirror, Joanie on Princess, and King Kelvin with his plunger | `enemy-boss-…` |

The six shrines and secrets have their stickers in `finds/icons`.

**The worried faces** are made by `source/worried.py` in memory. The driver files stay as they are. It turns the brows until their inner ends are up, paints an open, trembling mouth with clear skin around it, and adds sweat. DJ Coconut opens both eyes and Big Tuna stops winking.

## Tower pictures

![All 108 tiers, large and in a board tile](towers-overview.png)

`source/towers.py` renders all 108 tiers and the 9 plain towers from the tower models with one camera and one light. Every tower keeps one scale from tier to tier. `source/towers_frame.py` says how much each picture shows: 28 m, except for Kicker, Whistler and Big Phony, who don't fit. The five later towers bring their own table of parts, `source/tiers.py` in their folder. For every tier it also renders only the parts that tier adds. `source/towers_finish.py` puts both together for the upgrade board and Unreal. Sizes and rules are in `screens/README.md` under Building.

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

**The five newest cars** come from `python garage.py <car> icon`. The same script makes their two big pictures for the menus, on the buggy's own beach: `side` for the garage and `hero` for the driver page. They land in `<car>/renders` as PNG. It needs `bpy` 5.3.1 from pip and no graphics card, about two minutes a picture on four cores.

**The pictures that leave room for the signs in the menus** come from `python menu_cars.py <car> <side|photo>` and land in `art/screens/cars`, 1920 × 1080. It builds the same scenes as the older pictures and only moves the camera back until the car fits. `side` is for the garage: buggy, motorcycle, monster truck, lawnmower, swan, dragster, stretch limo, Snow Cat, Popcorn Harvester, piano and Lost Luggage. `photo` is for the page where you pick a car: every car but the two trucks, whose older photos fit. `points.json` there has the four points on each garage car where the lines from the signs end, and the box around the car, as left, right, top, bottom. `build_round.py` takes these pictures instead of the older ones.

`WORRIED=1 ONLY=pinchy zsh run.sh cast.py` renders both faces of a driver. `DEV=CPU` leaves the graphics chip alone. On Windows run `blender -b --factory-startup -t 3 -P effects.py` directly. It then renders on the CPU. Raw pictures go to `work/`, which git ignores.
