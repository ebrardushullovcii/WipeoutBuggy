# Test drives without Unreal

Drives every car over a map for many hours in about two minutes, and says where cars get stuck, stop dead, tip over, get thrown or miss a jump. It uses the game's own driving code (`BuggySim.cpp`, the cars' numbers from `data` and the code) and the triangles that are solid in the game.

The newest results are in [docs/map-smoothness.md](../../docs/map-smoothness.md).

## Run it

Needs Python 3.13 with `bpy` 5.3, `numpy` and Pillow, and clang or g++. No Unreal, no graphics card.

```
python3 -I sim/drive/export_world.py Coast work/drive     # once per change of the map
cd sim/drive
python3 drive.py Coast ../../work/drive 30                # 30 hours of driving
python3 report.py Coast ../../work/drive 20               # the 20 worst spots, worst first
python3 overview.py Coast ../../work/drive coast.jpg      # the map with these spots
python3 picture.py Coast ../../work/drive frames.json out # what the player saw
```

Maps: `Coast`, `Redwater`, `Dam`, `SaltRush`, `PipeDream`. `Dam@-50` is the dam with the lake empty. Races get one kind of driver that follows the road and takes the shortcuts now and then.

**A new map** needs its line at the top of `export_world.py`: the .blend and what's solid in it, the same as its import into Unreal.

**Invisible walls:** the table `data/map_guards.csv` is used too. `WB_GUARDS=none` leaves them out and `WB_GUARDS=other.csv` tries another table, so you can compare before and after.

## Files

| File | What it does |
| --- | --- |
| `export_world.py` | Solid triangles, recovery spots, geysers and the race's road from a map's .blend |
| `unreal.h`, `world.h` | Stand-ins for the few Unreal types that the driving code uses, and fast rays and sweeps |
| `car.h` | The car's body: weight, hits, landing, water, and the game's own help for cars that got stuck |
| `ways.h`, `drive.cpp` | The drivers, and what counts as trouble |
| `camera.h` | The game's camera |
| `drive.py`, `report.py` | Build and drive, then sort trouble into spots |
| `overview.py`, `picture.py` | The map from above, and what the player saw |

## Drivers

Careful, fast, jumping and boosting, off the roads, exploring corners, and random. After 2 seconds without moving, they reverse. In a race: careful, only gas, boosting, and wandering over the whole road.

A drive that hangs in one place for a minute counts once per kind of trouble. A wall that anybody can see counts little.

## Limits

- No surfers, towers or other cars, and not the rivals' own code.
- Unreal's physics for the car's body is rebuilt, not the original. Look at a spot in the game before a big change.
- The same seed gives the same drive only with the same build. `picture.py` needs frames from the build that found the spot.
