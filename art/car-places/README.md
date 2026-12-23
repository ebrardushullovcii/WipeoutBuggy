# Wipeout Buggy · Every weapon on every car

All 41 weapon parts now have places on all six cars: buggy, monster truck, ice cream truck, tow truck, motorcycle and the secret shopping cart. **Every set of six fits on every car.**

![All six cars with six weapons each](renders/all-cars.jpg)

## The lists

| Car | List | Places |
|---|---|---:|
| Buggy | [../more-weapons/places.json](../more-weapons/places.json), all 41 parts. [../last-weapons/places.json](../last-weapons/places.json) is a copy of the four from there | 200 |
| Monster truck | [../monster-truck/places.json](../monster-truck/places.json) | 218 |
| Ice cream truck | [../ice-cream-truck/places.json](../ice-cream-truck/places.json) | 216 |
| Tow truck | [../tow-truck/places.json](../tow-truck/places.json) | 251 |
| Motorcycle | [../motorcycle/places.json](../motorcycle/places.json), new | 319 |
| Shopping cart | [../finds/cart-places.json](../finds/cart-places.json) | 668 |

The rule and the format are the ones the game already reads: give each part its first place that nothing blocks. If a new part finds none, move the others, there is always an answer. Every block is written on both sides, so the order in which weapons are bought doesn't matter.

## What the game has to do

1. **Take the buggy's 41 parts from `more-weapons/places.json`.** The game knows a part only if it's in that list, so the last four weapons and the four parts from the cloud are in there now too.
2. **`each`: parts that sit on the car more than once.** `SawFish` (every wheel), `Ant_L` (both headlights) and `WaveTaps` (both sides) have a list with the position and turn of each copy on their first place. On their other places the second copy is the first one mirrored, left to right. The game always draws `WaveTaps` on its first place at the moment. That's wrong as soon as another one is picked (motorcycle and shopping cart), so please use the picked place.
3. **Motorcycle: parts are 0.62 times as big**, like in the game now. The positions are already meant for that size, so don't shrink them again.
4. **`needs`: racks.** While a part stands on a place with `needs`, show these racks, and hide all others. The cart has its own. The motorcycle's nine are in `motorcycle-racks.blend`, on the bike's origin. `racks.py` also writes the .glb, which isn't in Git. `Rack_Tail`, `_Low` and `_Shelf` stand behind, the others left and right. All of them lean with the bike.
5. **Shopping cart: `TsunamiFlippers`.** The first number of `at` is how far each half moves outwards, not a shift to one side.
6. **Motorcycle: `Ant_L` turns with the handlebars**, because the headlights do. `SawFish` turns with the wheels, as everywhere.

## Checked

- **All 2,543,728 possible sets of six, on each car.** None is left over. After that, 20,000 random sets per car with the game's own way of choosing, and none stayed without a place.
- **Real shapes:** every part with the space it needs through all its clips, against the car with its moving parts (wheels, steering, doors, crane), against all ten drivers, and against every other part.
- **The view:** places that hide more than 45% of what the driver sees ahead, or more than 25% of the road in the chase camera, are left out.
- The pictures above are drawn from the lists.

## Known limits

- On the buggy the tsunami's flippers have only one place, and there they brush Captain Crumbs, Lucky Lou, Professor Puddle and Sir Floats. That was so before. No other part touches a driver on the five main cars.
- On the motorcycle the fire ants on the headlights hide about 40% of the view from the driver's eyes. In the chase camera they don't matter.
- A few old places on the buggy are gone. The octopus on the passenger seat sat inside six of the drivers, and the bathtub on the hood hid the road.
- On the tow truck's sloping fenders, corner parts stand a little above the metal on one side.
- Not tried in Unreal. The `Spot_` helpers in the cars' .blend files are older than these lists, so use the lists.

## Rebuild

```
cd source
cc -O2 -o ../work/sets sets.c
./run.sh shapes.py             # the space each part needs
./run.sh cars.py               # the cars with their moving parts, and ten drivers
./run.sh fit.py tow-truck      # tests all places and all sets of six, for one car
python write.py                # writes all lists
python verify.py               # plays the game's choosing with random sets
./run.sh racks.py              # the motorcycle's racks
./run.sh show.py tow-truck 38 18 10 Flamingo SawFish Snowman Ant_L NightShift MumPhone && ./run.sh draft.py tow-truck 80 6
```

`spots.py` has the flat spots of each car, `parts.py` all parts. For a new weapon, add it to `parts.py` and run everything again. **Don't run `table` in `more-weapons/source/places.py` or `places.py` in the cars' folders any more**, they know fewer parts and would overwrite the longer lists.
