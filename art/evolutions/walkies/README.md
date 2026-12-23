# Wipeout Buggy · Walkies (tornado drift, evolved)

The tornado has turned from pink to stormy purple and bites. So he's on a lead: a spiked collar, a thick red lead, and a bone tag that says he's called Fluffy. He still wears the heart boxers, has the red sock in his teeth, and wags his tail.

![In the game's setting](renders/in-the-game.jpg)
![Level 5 on the left, the evolution on the right](renders/level-5-and-evolution.jpg)

| | |
|---|---|
| ![Front](renders/tornado.jpg) | ![Back](renders/back.jpg) |
| ![Face](renders/face.jpg) | ![Collar](renders/collar.jpg) |
| ![The lead on the washing machine](renders/lead.jpg) | ![Appearing, straining and shaking](renders/clips.jpg) |

One unit is one metre, Z up, front −Y, 24 fps. Made with the kit of `more-weapons`, with no downloaded models or generated images.

## Files

- `walkies.blend`: `Walkies`, `Lead` and `LeadKnot`, each with two lighter versions
- `icons/walkies.png`: the tornado's icon in the purple ring
- `source/`: everything needed to rebuild it. The shared tools are in `../frying-pan/source`

The `.glb` is not in Git. `package` below writes it.

## Pieces

| Piece | Origin | Size | Triangles (full, lighter, lightest) | Bones |
|---|---|---|---|---|
| `Walkies` | On the ground, middle. The face and the ring for the lead are at −Y | 6.5 m wide, 8.7 m high | 24,700 / 8,892 / 3,211 | 40 |
| `Lead` | Start of the piece, runs along +Y | Exactly 1 m, 0.42 wide | 120 / 60 / 30 | – |
| `LeadKnot` | Bottom of the swivel. +Y points at the tornado | 0.6 m | 1,130 / 452 / 168 | – |

`Walkies` has the same scale as `Tornado`, so the game's size (radius ÷ 3) stays right: 1.5 at the level 5 radius of 4.5 m.

| Clip | Frames | |
|---|---|---|
| `Fluffy_Loop` | 49, loop | Strains at the lead, wags, flashes |
| `Fluffy_Appear` | 31, once | Pours up from the ground, pulls up his shorts, and the collar snaps shut |
| `Fluffy_Shake` | 39, once | Shakes like a wet dog from frame 5 to 25, then he's gone |

The clips are called Fluffy because the game takes every clip with "Walk" in its name for a loop.

Named places: `lead` is where the lead is hooked in, and `catch_1` to `catch_8` are the seats of caught surfers. They go round by themselves.

## What the game has to do

None of this exists yet. The numbers are starting values.

1. **He belongs to the car** instead of hunting by himself, for as long as a drift tornado lasts.
2. **Where he goes.** The plan says behind the car. The camera sits 6.6 m behind the car and 2.9 m high, so there he'd be behind the camera and nobody would see him. The picture shows what does work: he strains **ahead and to one side**, about 11 m out. Steering swings him across to the other side, late and with some overshoot, like a weight on a rope.
3. **Turn −Y to the car,** and tip the whole piece up to 12° away from where he's swinging to.
4. **The lead** goes from the spot `lead` to `LeadKnot`. Put `LeadKnot` on top of the washing machine (`Washer`, 0.74 m above its origin) and turn its +Y to him. The lead starts at (0, 0.32, 0.13) of the knot. Lay one `Lead` per metre, stretched a little along Y so they meet, with about 0.2 m of sag. Width and thickness look right at 1.35.
5. **Whoever he catches** goes to a free seat and plays `Surfer_Spun`, which exists, at the surfer's normal size. That's eight at once. Now it's three.
6. **At the end** play `Fluffy_Shake` and throw everyone off between frames 5 and 25.

For `PIECES` in `Game/Tools/bake_props.py`: `'walkies': dict(Walkies=dict(spots=['catch_1', 'catch_2', 'catch_3', 'catch_4', 'catch_5', 'catch_6', 'catch_7', 'catch_8', 'lead']), Lead={}, LeadKnot={})`.

**F1 menu:** a line that calls him, the length of the lead, how far to the side he goes, how strongly steering swings him, how long he lasts, and his size.

**Sounds still needed:** a growl that's half dog and half wind as a loop, a bark when he appears, the lead creaking when it's taut, and the wet shake at the end.

## Checked

`check` runs the `.glb` through the game's own `bake_props.py`. Every pose matches the `.blend`, the loop closes, and no point has more than three bones. Not tested in Unreal.

## Known limits

- The lead has no movement of its own. The game has to bend it.
- The storm cloud is made of round balls. Up close you can see that.
- The knot was only tried on the washing machine's first place, on the roof. On the second one, the passenger seat, the lead would go through the roof.

## Rebuild

```
cd source
python paint.py                      # the maps
python run.py package                # walkies.blend and .glb
python run.py check
python run.py pictures               # close-ups, into work/
python run.py stage walkies 100 32
```

Needs Blender 5.3 as a Python module (`bpy`), Pillow and NumPy.
