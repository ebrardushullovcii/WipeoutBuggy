# The Shark Rider under the snow

**Models by an agent, 26 December 2026.** The halfway boss of the ski valley. She's the Shark Rider from Redwater with the same bones, movements and sizes, dressed for the cold.

![From the front](renders/front.jpg)

[From the side](renders/side.jpg) · [Biting](renders/bite.jpg) · [Beaten](renders/beaten.jpg) · [What she pushes up when she swims under the snow](renders/snow.jpg)

- **The shark has a cold:** a bobble hat, a scarf, a frozen runny nose, icicles for eyebrows, snow on its back and skis under its fins. Joanie wears ski goggles and a scarf.
- **It swims under snow, not sand.** The fin, the bow wave and the burst are Redwater's, with their sand turned into snow.

| File | What it holds | In the game |
|---|---|---|
| `winter.py` | Her winter things, on top of `../shark-rider.blend` | `Shark0Ski` to `Shark3Ski`, one for each step of damage, three distances each. 48,700 to 63,900 triangles near, about 5,200 more than on Redwater |
| `snow.py` → `snow.blend`, `snow.glb`, `snow-color.png` | Fin, burst and bow wave with their clips | `Snow_Fin`, `Snow_Bulge`, `Snow_Wake` |

## Get them into the game

- **The snow:** `.\Import-Pieces.ps1 -Map Ski` in `Game\Tools`, together with the map's other pieces. No Blender needed.
- **Her clothes:** made as finished Unreal files, handed over with the pull request. To make them again: `python bake.py <ArtCache> <crowd.json>` with Blender's Python, then the import's `clothes` stage.

Without the files she looks as she does on Redwater.

## See them

- F1, "Newer enemies": the switch for the clothes of the boss who comes back halfway.
- F1, "Ski": "The map's own models" switches between snow and Redwater's sand.

## To check in the game

- Whether the light snow of the fin and the bow wave stands out enough on the white ground. Its shaded side is blue for that reason.
- The skis when she turns sharply or bites.
