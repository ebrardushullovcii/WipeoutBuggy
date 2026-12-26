# A map's own models

**How it works, written by agents on 26 December 2026.** For whoever gives one of the new maps models of its own: what its trick throws around, animals to look at, the hats that are won there.

Each map has **a set of its own**: a list, a picture of movements, a paint and a folder. No other map loads it, and a change to it never bakes or imports anything of another map. So several people can work on several maps at once. The weapons' shared `props.json` and its picture stay as they are.

## What to write

One file, `Game/Tools/pieces/<Map>.py`, named like the level: `Ship`, `Corn`, `Airport`, `Moon` or `Ski`.

```python
# The art file, from the art folder and without its ending. A .blend, or a .glb that is in Git already.
PIECES = {
    'map-airport/pieces/airport-pieces': dict(
        Suitcase_1={},                                   # hangs on the object Suitcase_1
        Belt_Arrow=dict(shadow=0),                       # casts none
        Pigeon=dict(root='PigeonRig', spots=['Seat'])),  # another name in the .blend, and a place that the game asks for
}
# The hats won on this map. Every hat is called Hat_<Name>, like its row in data/tank_hats.csv.
HATS = {
    'map-airport/hats/airport-hats': dict(Hat_Windsock=dict(root='Hat_Windsock_Rig')),
}
LOOPS = r'Idle|Walk'  # clips that go round. All others stop at their end
```

What a piece can say is the same as in `bake_props.py`: `root`, `only`, `but`, `spots`, `lod`, `clips`, `shadow`, `hide`, `paint`, and here also `first`, the clip it plays when the code names none.

**Names:** every piece is its own file, and two may not differ only in capital letters. **Paint:** pictures only. Colours in the points are lost, so put flat colours in one small picture that all pieces of the map share. The fewer paints a piece has, the fewer draw calls it costs. **What isn't for the game** goes into a collection with `Studio` in its name.

**Commit the `.glb` beside the `.blend`**, so the import needs no Blender. `export_pieces.py -- <art folder> --beside Airport` writes it.

## Getting it into the game

```powershell
.\Import-Pieces.ps1 -Map Airport
```

Afterwards there are only new files, all with the map's name in them:

| Set | List | Folder | Paint |
|---|---|---|---|
| The map's own models | `Content/Data/pieces-Airport.json` | `/Game/Art/Pieces/Airport` | `M_PiecesAirport`, and `M_PiecesAirportGlass` if something is see-through |
| Its hats | `Content/Data/hats-Airport.json` | `/Game/Art/Pieces/AirportHats` | `M_PiecesAirportHats` |

The game reads the list once, when the map opens. Ordinary imports use exported models. Only an explicit `-Step export` runs Blender. Rebuild [the moving boxes](move-boxes.md) after import. Map pieces use the full mesh path in the table so two maps can both call a model Pigeon. A cloud machine runs the same steps by hand: `bake_pieces.py` and `build_content.py` in Unreal with `WB_STAGES=pieces` and `WB_PIECES=Airport`.

## Showing it

In the map's trick file, from `Draw()`:

```cpp
if (Shows("Suitcase_1")) Art().Put("Suitcase_1", FTransform(FPropArt::Facing(Yaw), At), "Idle", Time);
else Put(EToyShape::Cube, ...); // the plain shape stays, for whoever hasn't imported it yet
```

- `Shows` is false without the model, and with "The map's own models" switched off on the map's F1 page.
- **Only `Put` what is near enough to be seen.** What is outside the picture is left out by itself, but the code around it still runs.
- Give something that moves an `FPropMemo` that stays with it, so that it's sharp in motion.

## Hats

A row in `data/tank_hats.csv` with the map's name in `Map` is all the game needs to find the hat. The level prepares the hat you wear and the ones you can win there. Picking another in the garage or F1 prepares it on the spot. A missing model leaves the hat in your collection and the garage tells you why you can't see it.

A new goal needs no change in `TankHats.cpp`. Think of a word for the `Goal` column and count it where it happens:

```cpp
FTankHats::Add("PigeonsUp");           // one more
FTankHats::Best("BeltRide", Metres);   // only the best try counts
```

Its icon is `icons/<Icon>.png` beside the art file, 512 × 512, with the name from the `Icon` column. The same import puts it into `/Game/Art/Screens`. [art/map-airport/airport-hats](../art/map-airport/airport-hats/README.md) shows how to draw icons and test the fit with the tools of the first nine hats.

The hat is won as soon as the number in `Amount` is reached. The count belongs to one round, is saved with it, and shows on the F1 page "Surprises".
