# The airport's "PARK HERE" sign, imported in the cloud

**Two parts that belong together: one commit to take, and two imported files to unpack.** Nothing has to be imported on the PC. Don't merge the whole branch, the files in this folder have no place in `after`.

- **Built on:** `after` at `674415ec`, which has the airport's finished look
- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container

## What was wrong

The round pad of the engine test lay on the runway's zebra stripes, and both were painted at the same height. So they showed through each other in jagged patches. And the words "PARK HERE" stood on their head for a car that arrives.

Now the four stripes under the pad are gone, and the words face whoever drives up to the engine. [The picture](../../art/map-airport/renders/look/10-engine-test.jpg) shows it from Blender.

## Put it in

1. **Take the commit** "Airport: the engine test's round sign no longer lies in the zebra stripes": `git cherry-pick 1d7eb2b3`. It has two changed lines in `look/skins.py`, the map file, one picture and the map's new check number in `data/ground-checked.json`.
2. **Unpack `airport-sign.tar` in `Game`.** It replaces two files in `Content/Art/Maps/Airport/Meshes`: `Odd_spots_float.uasset` and `Runway_paint_float.uasset`. `new-files.txt` lists both with their check.

**No import stage has to run, and nothing has to be compiled.** The level file stays as it is, because both pieces keep their names and places.

## Checked in the cloud

- **Only these two pieces changed.** After the import, the other 127 files of the airport are the same as in the first delivery, byte for byte. In Blender's export, every other piece is the same file as before, too
- **Both load in Unreal** with the same paint as before, without collision, like all paint on the ground
- **Nothing solid moved,** so the walking grid `data/ground-airport.bin.gz` came out as the same file, and no test drive had to run again

**Not checked:** how it looks in Unreal. The cloud's pictures from Unreal aren't reliable, so the picture is from Blender. Please look at the engine test once on the PC: the pad shouldn't flicker any more, and the words should read from the runway's side.
