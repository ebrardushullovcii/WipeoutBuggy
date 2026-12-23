# Brain Freeze 02 · Freezer

A sleepy, unimpressed penguin on an old beach fridge. Blizzard gives it arms and a snowball bigger than its head. Ice Beam turns its beak into a ray cannon.

Open **freezer.blend** for the base view. The Outliner has one collection per module. Use its eye to preview a module and its camera switch for rendering. **freezer.glb** carries all 36 mesh nodes at their assembly positions, so a generic viewer shows every option at once. Keep the node hierarchy and set visibility from the module prefix before the first game frame. Each node also carries `Module` and `BaseVisible` extras. Two materials, enamel and glow, share one packed color map and one packed roughness/metal map.

## Visibility

Start with **Core + Cap + Bill**. Each row changes the previous tier. Apply both paths independently: one can reach 6 while the other stops at 2. A prefix applies to every mesh with that prefix followed by an underscore.

| Tier | Show | Hide | What you see |
|---|---|---|---|
| Blizzard 1 · slows more | B1, Gust | — | Two big fans on the fridge shoulders blowing curls of cold wind |
| Blizzard 2 · icy roads | B2 | — | A slab of ice over the whole square, an icing plough and a yellow skid sign |
| Blizzard 3 · giant snowballs | B3, Load | — | **Transformation:** two flipper arms in red mittens heave a giant snowball overhead, with three spares in a rack at the back |
| Blizzard 4 · snowmen | B4 | — | Two snowmen on the plough holding STOP signs |
| Blizzard 5 · snowstorm | B5 | Gust | A turning ring of snow clouds, wind and snowflakes |
| Blizzard 6 · Ice Age | B6 | B3, Load, Cap | The frozen planet with its moons, crystal crown and shoulder snowmen |
| Ice Beam 1 · longer range | E1 | — | A long striped spyglass |
| Ice Beam 2 · longer freeze | E2 | — | Two frozen hourglasses |
| Ice Beam 3 · constant beam | E3 | Bill | **Transformation:** the beak opens into a ray cannon with a live beam, fed by a glowing reactor on the penguin's back |
| Ice Beam 4 · double damage | E4 | — | A big 2x starburst and a red crosshair on the spyglass |
| Ice Beam 5 · ice burst | E5 | — | Two round bombs with lit fuses, bursting into ice |
| Ice Beam 6 · Absolute Zero | E6 | E3 | The snowflake wheel and the split crystal lance |

For example, Blizzard 6 with Beam 2 shows Core, Bill, B1, B2, B4, B5, B6, E1 and E2. Beam 6 with Blizzard 2 shows Core, Cap, E1, E2, E4, E5, E6, B1, B2 and Gust.

`Gust_Swirl` and `E3_FX_Beam` are frozen samples of effects. Swap them for real effects in the engine. Nothing is missing when they are hidden.

## Placement and motion

Blender meters, Z up, front −Y. The root `Core_Icebox` is at (0, 0, 0) on the ground. Everything that touches the ground stays inside the 8 × 8 m square. Above the ground these reach past it, measured from the center: road snowmen 4.6 m forward, hourglasses 4.6 m, fans 5.3 m, arms 5.6 m, wind curls 6.1 m to the side, and the turning storm 7.7 m all around. For Unreal, keep separate components and preserve local transforms. Check that 1 m becomes 100 cm after import. The axes below are in Blender space.

| Node | Drive |
|---|---|
| Core_Penguin_Yaw | Continuous local Z at 8.01 m. Carries the head, scarf, arms and upper modules. |
| Core_Gimbal_Pitch | Local X at (0, −2.51, 10.96) m. Use −10° up to +30° down. Drives the beak, ray cannon and lance. |
| B1_Rotor-1, B1_Rotor1 | Spin each on local Y about its own angled hub. |
| B3_Flipper_Heave | Local X at (0, 0, 8.95) m, the shoulders. Wind up to −35°, release at +12°. |
| Load_Snowball | Center pivot, child of the arms. Detach at release and hide during reload. |
| B5_Whiteout_Spin | Spin on local Z around the neck. |
| B6_IceAge_Globe, B6_Moons_Orbit | Independent local Z spins at the globe center. The moon axis has a built-in tilt. |
| E3_Core_Spin | Local Z at (0, 3.85, 16.35) m, inside the reactor claws. |
| E6_AbsoluteZero_Spin | Local Y at the center of the rear wheel. |

Fire along the gimbal's local −Y. Use offsets of 1.85 m for the chill jet, 4.7 m for the ray cannon and 6.54 m for the split lance. Motion is pivot-ready with no baked animation. The long beam, frozen victim, crowd, buggy and beach appear only in the renders.

## Budgets and checks

| Build | Rest height | Active triangles |
|---|---:|---:|
| Base | 15.14 m | 39,886 |
| Blizzard 3 | 20.84 m | 63,356 |
| Blizzard 6 | 22.81 m | 82,436 |
| Blizzard 6 + Beam 2 (heaviest) | 22.81 m | 89,450 |
| Beam 3 | 19.69 m | 60,804 |
| Beam 6 | 22.23 m | 63,846 |
| Beam 6 + Blizzard 2 | 22.23 m | 75,292 |

All 33 legal pairs were rendered together and checked for parent visibility, ground contact, footprint and triangle count. A clean Blender GLB import matched the original mesh names, hierarchy, origins, bounds and triangle counts. Sampled mesh intersection sweeps covered yaw, pitch, throw, fans, reactor core, storm, globe, moons and wheel. The only contact left is soft storm cloud brushing the scarf tails. Unreal import and gameplay still need testing.

The penguin, fridge, beanie, beak, globe, moons, crown, mortar, beam cage, wheel and lance are vertex for vertex the first version.

## Rebuild

Run from this directory in a POSIX shell (Git Bash on Windows) with Blender 5.3.1 on the path as `blender`. `paint.py` needs NumPy, Pillow and the stock Windows or macOS fonts, and writes both maps to `work`. The shots read the neighboring hero-buggy and surfers assets, and use OptiX on Windows or Metal on the Mac.

```sh
mkdir -p work && (cd source && python3 paint.py)
blender -b -P source/build.py -- save
blender -b freezer.blend -P source/verify.py
blender -b -P source/check.py            # add -- 0, 1, 2 or 3 to run one quarter
blender -b -P source/combinations.py
source/render 100 48 hero renders
source/render 100 48 action renders
source/render 100 48 top renders
source/render 100 48 path-blizzard
source/render 100 48 path-beam
python3 source/labels.py
```
