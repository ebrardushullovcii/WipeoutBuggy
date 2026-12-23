# Pieces for Redwater

Landmarks that are still missing on the map, the most useful first. The idea behind all of them: **Redwater Harbour has everything a harbour needs, except water.** Until a piece is finished, the plain one from the layout stands in its place.

Each finished piece goes into its own folder here: the script, one small `.blend` with only its meshes, and two pictures, one of them from the driver's seat with the buggy from `art/hero-buggy/buggy.blend` for scale.

## For all of them

- **The look:** open `redwater-look.blend`, the pictures `renders/look-*.png` and the guide `look/README.md`, all in `art/map-redwater`. The tools are in `look`: `brush.py` makes chunky painted shapes with the right materials, and `harbour.py` and `town.py` are examples. The colors come from there too.
- **Metres, Z up. Heights are measured from the piece's origin,** which sits on the ground.
- **No textures.** Paint goes into the vertex color layer `Dye`, which `brush.py` does by itself. Only the materials that `look/build.py` makes: Redwater enamel, cedar, brass, stone and clay.
- **What stops the car and what doesn't are separate meshes.** The first has the name below, the second has ` • trim` behind it, for example `Sand ferry • trim`. Railings, ropes, flags and signs are always trim. The game only collides with front faces, so all faces point outwards.
- **Funny signs** in English with large letters. No real brands. Letters are meshes, with no fonts in the file.

## 1 · The Sand Ferry

`Sand ferry`, placed 4 times, where the surfers arrive. **The map needs this one the most.**

A landing ferry that had to get here without a sea, so it now runs on two giant caterpillar tracks. Bow ramp down, lifebuoys everywhere, a name board: "NEXT STOP: BEACH". The flag at the stern says "ON TIME SINCE 1911".

- About 34 m long and 11 m wide, with the deck 4 to 5 m high. The bow points along +X, and that's where the surfers walk off.
- **Cars drive over it lengthways in both directions:** up the bow ramp, across a deck that is at least 8 m wide and completely clear, and off the stern as a jump. Slopes of 20° at most and no steps. The sides slope outwards too, so a car slides along them. Bridge, funnel and flags stand outside the lane.
- Up to 12,000 triangles.

## 2 · The Express Ferry

`Express ferry`, the map's cannon, once.

A cannon made from an old ship's funnel: "EXPRESS FERRY. 6 SECONDS. NO WATER NEEDED". A ticket booth beside it, and a timetable with one departure: "NOW".

- The barrel is 7 to 9 m long and 6 m thick, points along +X and 55° up from the horizon. The origin is on the ground in the middle of the muzzle's foot.
- **Cars drive in from every side.** Within 5 m of the origin the ground stays free, with nothing above knee height, because that's where the car gets fired. So the barrel rises behind it like a slide. Booth and signs stand at least 9 m away.
- Up to 8,000 triangles. Please add a landing pad, `Express ferry landing`: a flat painted target 12 m across, "ARRIVALS".

## 3 · The Lock

`Harbour lock`, the arrival gate, once.

A canal lock in the middle of the desert, for the race that ends here. Two lock towers with water gauges at zero, a keeper's cabin on the bridge and a traffic light: "PLEASE WAIT FOR WATER".

- Cars drive through along X. The opening is 21 m wide and stays clear up to 11 m. The towers stand at Y −12 and +12, each 3 × 3 m at the foot and about 15 m high, with the bridge on top.
- The gate itself is a **separate** piece, `LOCK • rising barrier`: 21 m wide, 1 m thick, 4.5 m high, bottom edge at 0. The game lifts it by 6.2 m.
- Cars only touch the towers. Up to 10,000 triangles together.

## 4 · The Water Mine

`Water mine portal`, placed twice, at both ends of the mine.

They've been digging for water since 1911. The sign says "WATER MINE No. 1. FOUND SO FAR: SAND". A winding tower on top with a bucket on a rope, a diver's helmet as its lamp, and a pipe that drips dust.

- A frame in front of a hall mouth that is 24 m wide and 8.2 m high. Cars drive through along X. **Free opening: 22 m wide, 5 m high.** The frame may be 1.5 m deep and stands outside the hall. The hall's roof is a runway for cars, so **nothing above 8.2 m within 8 m on either side of the middle.** The winding tower goes to one side, beyond Y 9.
- Up to 9,000 triangles.

## 5 · The submarine Optimist

`Submarine Optimist`, once, in the great dune sea.

Surfaced where there's nothing to surface from. Periscope up, hatch open, a rubber duck on the bow. On its side: "DIVES: 0".

- 32 m long and 6 m wide, with about 4 m of hull above the sand, bow along +X.
- **Cars drive over it from both sides and lengthways:** the hull is a smooth, round back, and bow and stern run out flat into the sand. The hull continues 3 m below the origin, so it can sit in a dune. The tower (at most 2.5 m wide) is the only thing that stops a car, and it stands towards the stern.
- Up to 8,000 triangles.

## 6 · The Regatta

`Regatta stand` and `Regatta start`, once each, at the racetrack.

A grandstand for the Redwater Regatta, "POSTPONED UNTIL FURTHER NOTICE". Empty seats, one skeleton with a flag who's still waiting, and eight rowing boats on wheels as the starting grid.

- **Stand:** 18 × 7 m, 8 m high, faces −Y and stands beside the track, so nobody drives on it.
- **Start:** an arch over the track along X, **free opening 22 m wide and 7 m high,** with slim posts.
- Up to 12,000 triangles together, the grid included.
