# Crop Circle County · how the corn field looks when it's finished

![The whole county from above](../renders/look-high.jpg)

A quiet farm county, one evening after something landed. Everything in this folder dresses the layout in **../map-corn.blend**. The finished map is **../corn-look.blend**. Open it in Blender 5.3.1.

The theme follows [the plan for this map](../../../docs/next-maps/corn.md), which agents wrote and **the owner hasn't decided on**. If it changes, only this folder has to.

[Stranded Bow](../renders/look-gate-ship.jpg) · [Bus Stop](../renders/look-gate-bus.jpg) · [County Fair](../renders/look-gate-fair.jpg) · [Barn Dance](../renders/look-gate-barn.jpg) · [Way out to the race](../renders/look-race-gate.jpg) · [Scarecrow](../renders/look-scarecrow.jpg) · [Popcorn silo](../renders/look-silo.jpg) · [UFO](../renders/look-ufo.jpg) · [Barn roof](../renders/look-4-barn-roof.jpg) · [Greenhouses](../renders/look-5-greenhouses.jpg) · [Big ramp](../renders/look-7-big-ramp.jpg) · [Start](../renders/look-1-start.jpg)

## What's there

- **The ship.** UNSINKABLE 7 ran aground in the corn. The farmer has left a parking ticket. The gate next to it is made of what fell off.
- **The scarecrow** is a lifeguard, 32 m tall. It hasn't lost a swimmer yet.
- **The popcorn silo** pops when you drive under it. Official supplier to the moon.
- **The UFO** hangs over its favourite crop circle with three judges and their score cards. A cow has been stuck halfway up since Tuesday.
- **The bus stop.** The last bus left in 1974. For the next one, ask the cow.
- **Round kickers** are pies on a picnic cloth, **the big ramp** is a farm's long table, **sunken barns** are roofs with a message for whoever flies over, and tomatoes watch from the **greenhouses**.
- **All around** lies a patchwork of fields with farms, orchards and lit windows, up to violet hills.

## What stays exactly the same

`verify.py` compares the game's own export of both maps: the same 127 markers, the same ground, triangle for triangle, with the same grip, and the same 38 solid shapes. Everything new is only there to be seen, except 40 light things that the car knocks over, such as bales, signs and weathervanes.

- **Solid shapes** of the layout are now called `… Solid`. The game uses them to stop the car and never draws them. The finished piece stands around each.
- **Roofs, planks, glass and pies** take their heights from the ground and lie 2 to 5 cm above it, a little more over sharp ridges. `cover.py` finds places where the ground would look through.
- **Grip** depends on the ground's colours. The layout's colours stay in a second layer, `Kind`, and `export_art.py` reads that one.
- **The race gate's barrier** keeps its outline, because that piece stops the car itself.

## What survives a change of layout

Nearly everything. Places come from `work/map.json`, heights from `work/map.npz`. Change `source/design.py`, then:

```bash
python source/land.py && python source/build.py       # the layout, as before
python look/build.py                                  # all of this again, about 10 seconds
python look/verify.py                                 # its first lines say which two exports it needs
python look/cover.py                                  # does the ground look through a roof?
python look/photo.py [view ...]                       # pictures
```

By hand stand only: 12 signs, 6 mailboxes and the farms outside. Signs look for free ground by themselves.

| File | What's in it |
| --- | --- |
| `build.py` | Puts everything in its place |
| `paint.py` | The ground's colours, one per square metre |
| `crops.py` | Corn, straw, sunflowers, pumpkins, grass, hedges and trees, each with simpler versions for far away |
| `roofs.py` | Barn roofs, greenhouses, big ramp, pies |
| `county.py` | Gates, race gate, ship, scarecrow, silo, UFO, signs, farms, clouds |
| `evening.py` | Sun and sky for the pictures. The game's are in `../game/Corn.json` |
| `kit.py` | The palette and shared tools |

**For the race Short Cut:** every piece is built round its own origin, so `county.gate_fair()` or `roofs.pie(0)` work anywhere. Its corn is the same mesh as here, so it already has the new one.

## Corn

| | Up to 35 m | Up to 110 m | Beyond |
| --- | ---: | ---: | ---: |
| Triangles per patch, before | 360 | 72 | 12 |
| **Now** | **324** | **72** | **12** |
| Flat patch, before | 360 | 72 | 12 |
| **Now, combed straw** | **106** | **10** | **10** |

Plants are cut from leaves that aren't see-through, so nothing is drawn twice. Straw is brighter than standing corn, which helps to see lanes, the layout's known weakness.

All three levels of standing corn have the same gold, so no line shows where one takes over from the next. Straw has ragged edges that slide under the neighbour's, and it's only turned by half turns, so no squares show.

## Light enough?

| | Corn field | Redwater | The dam |
| --- | ---: | ---: | ---: |
| Triangles, plants left out | 1.2 million, 0.8 of them ground | 2.65 million | 8.1 million |
| Placed pieces, plants left out | 212 | 1,159 | 9,163 |
| Materials | 10 | 10 | 21 |
| Loose things to knock over | 40 | 46 | 143 |

Another 5,050 small plants and trees of 15 kinds are drawn in batches, one per kind.

**Shadows cost the most on the PC,** so nothing that sways or moves on this map casts one: not corn, sunflowers, hedges, trees or the loose things (`knock_shadow` in `Corn.json`).

Nothing on this map is see-through. **Frame rate hasn't been measured,** the cloud can't do that. On the PC, look at:

1. **The start, looking north-west, and the middle of the field.** Compare "Show corn" on and off on the F1 page "Corn". Corn is most of the picture.
2. **The flight out of the popcorn silo,** the highest view of the whole map.
3. **A long drive through standing corn,** because every flattened patch renews its block of 8 × 8. Compare "Flat corn shows combed straw" on and off.
4. **The greenhouses with the barn dance behind,** where most pieces are in view.

If something has to go: "Whole plants up to" first, then grass (`Tuft`, `seen_m` in `Corn.json`).

## Known limits

- The colours of sky and sun in the game were set by numbers, not by eye. They need one look on the PC.
- The painted ground, the sky and the light haven't been seen in Unreal yet, because the cloud's software graphics card can't draw them.
- Nobody has driven it yet.
