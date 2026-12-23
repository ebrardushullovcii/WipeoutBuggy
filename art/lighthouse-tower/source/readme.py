# Writes ../README.md from parts.json and work/sizes.json, so the tables always match the model. python readme.py
import json,os
H=os.path.dirname(os.path.abspath(__file__));J=json.load(open(H+'/../parts.json',encoding='utf8'));T=J['triangles'];P=J['parts'];C=J['channels'];heavy=max(T,key=lambda k:T[k][0]);t=lambda k:' / '.join(f'{x:,}' for x in T[k]);code=lambda L:', '.join(f'`{n}`' for n in L) or '-'
import tiers
rows=lambda p:'\n'.join(f"| {k} | {tiers.TIERS[k][0]} | {tiers.TIERS[k][1]} | {code(J['tiers'][k]['show'])} | {code(J['tiers'][k]['hide'])} |" for k in(p+str(i) for i in range(1,7)))
def who(n):return [m for m in P if m.endswith(n[1:]) and '_KO_' not in m] if n[0]=='*' else [n]
pv=lambda n:', '.join(f'{x:.2f}' for x in P[n]['pivot'])
moving='\n'.join(f"| {code(who(n))} | {d} | `{P[who(n)[0]]['parent']}` | {pv(who(n)[0])} |" for n,d in C.items())
extra='\n'.join(f"| `{n}` | {d} | `{P[n]['parent']}` | {pv(n)} |" for n,d in J['extra'].items())
mv='\n'.join(f"| `{n}` | {'loop' if m['loop'] else 'once'} | {', '.join(f'{k[0]:g} s {k[1]}' for k in m['keys'])} | {m.get('note','')} |" for n,m in J['moves'].items())
tri='\n'.join(f"| {i} | {t(f'S{i}L0')} | {t(f'S{i}L2')} | {t(f'S0L{i}')} | {t(f'S2L{i}')} |" for i in range(1,7))
open(H+'/../README.md','w',encoding='utf8',newline='\n').write(f"""# Glare 08, the lighthouse

> "I saw that."

![Glare next to the buggy](renders/hero.png)

A slim striped lighthouse with one enormous eye. She has won every staring contest since 1887, and the sign by her door counts the days since her last blink. When she gets knocked out she blinks, and the sign goes back to zero.

- **Base tower:** 17.8 m to the roof, 18.5 m with the weather vane, {T['S0L0'][0]:,} triangles
- **Heaviest allowed mix:** Searchlight {heavy[1]} + Lookout {heavy[3]}, {T[heavy][0]:,} triangles
- **Tallest:** 24.5 m (Searchlight 6) and 24.0 m (Lookout 6)
- **Units:** meters, Z up, front is -Y, origin at the middle of the base on the ground
- **Not the map's lighthouse:** that one is short and thick with red and white bands. Glare has a navy and cream spiral and an eye

## Files

- `lighthouse-tower.blend` opens on the base tower. For any other tier or mood, open the text `show_tier.py` inside it, set the numbers and press Run.
- `lighthouse-tower.glb` has every part at once. `lighthouse-tower-lod1.glb` and `-lod2.glb` are the lighter versions for the distance, with the same part names, pivots and materials, but without the pictures. GLBs are not in Git, `build.py` writes them.
- `parts.json` has everything on this page for a script: tiers, pivots, triangles, moves.
- `source/Glare_Color.png` (4096) and `source/Glare_ORM.png` (2048, green is roughness, blue is metal) are the only two maps.

## Which parts each tier shows and hides

Start with the base parts, then apply every tier the tower owns, Searchlight first, then Lookout, each from 1 up. For each tier, show its parts, then hide the ones listed. One path can go to 6, the other to 2 at most.

**One extra step:** at Searchlight 6, move `GL_Crane` up by {J['crane_lift']['S6']} m. At Lookout 6, move it up by {J['crane_lift']['L6']} m.

Base parts: {code(J['base'])}

| | Does | Looks like | Show | Hide |
|---|---|---|---|---|
{rows('S')}
{rows('L')}

![Searchlight 1 to 6](renders/path-searchlight.png)
![Lookout 1 to 6](renders/path-lookout.png)

## Loose pieces

No tier shows these. The game switches them on.

| Part | What it is | Parent | Pivot (x, y, z in m) |
|---|---|---|---|
{extra}

**Beam:** it starts at the pivot of `GL_FX_Beam` and runs along the eye's local -Y. With the magnifying glass, use `S3_FX_Beam` and `S3_FX_Focus` instead. All see-through pieces share the material `M_Glare_Beam`, so one Unreal material can replace them.

## Moving parts

`GL_Root` > `GL_Sway` (shaft) > `GL_Crane` (neck) > `GL_Yaw` (head turns) > `GL_Pitch` (head nods) > `GL_Eye`. All of these except `GL_Eye` are empty pivots without a mesh. Axes are Blender's.

| Part | Movement | Parent | Pivot (x, y, z in m) |
|---|---|---|---|
{moving}

The two rings and the moons of Lookout 6 are tilted in the file. Keep that tilt and spin them on their own axis, then they stay out of her gaze from a distance. Close up and from below, one can still drift across.

**Aiming:** turn `GL_Yaw` to the target. The head nods first, up to 15 degrees, and the eyeball does the rest, up to 28 more. With the glass it's 23 more, and `S3_Glass` gets the same angle as the eye. That covers everything farther than about 15 m from her foot, or 18 m with the glass. Closer than that, lean the neck forward.

## Moods and moves

![Rest, unimpressed, saw that, watching, burning, knocked out](renders/moods.png)

The seven poses are in `parts.json` as angles, shifts and scales for each part. Everything is slow except being knocked out. Ease in and out between the poses.

| Move | Plays | Poses | Notes |
|---|---|---|---|
{mv}

## Triangles

Full model / lighter / lightest. The base tower has {t('S0L0')}.

| Tier | Searchlight | with Lookout 2 | Lookout | with Searchlight 2 |
|---|---|---|---|---|
{tri}

## Materials

`M_Glare_Paint`, `M_Glare_Glow` (same color map, also as light), `M_Glare_Glass` and `M_Glare_Beam` (both see-through, no picture).

## Room she needs

- **Ground:** everything below 6 m stays on the 8 x 8 m square.
- **Up high:** the magnifying glass reaches 7.9 m from the middle, the horn 7.8 m, the small moons 7.7 m and the binoculars 7.1 m. Linked squares are 18 m apart, so two towers can only touch if both reach straight at each other.
- `clearance.py` moves every part through its whole range in all {len(T)} allowed mixes. What still touches is meant to: eyelids slide over the eye, eyebrows brush the fins, and the neck sits inside the shaft.

## On the coast map

![Magnifying glass at work](renders/action.png)
![From the driver's seat, 60 m away](renders/seat.png)

## Rebuild

From `source`, with Blender 5.3 and Python with Pillow and NumPy. The signs use Arial Black and Bahnschrift from Windows.

```sh
python paint.py                                   # both maps
python look.py look.png "0,0 6,0" front,face      # quick look without Blender, in seconds
python clearance.py                               # moving parts, sizes. Also without Blender
blender -b -P build.py -- save                    # blend, three GLBs, parts.json
python ../../privacy.py clean ../lighthouse-tower.blend   # takes folder names out of the file. Needs zstandard, Blender's own Python has it
blender -b -P verify.py                           # opens all of them again and compares
blender -b -P shots.py -- hero,searchlight,lookout,moods 100 64 ../renders
blender -b -P coast.py -- action,seat 100 64 ../renders
blender -b -P icon.py && python icon.py
python readme.py
```

`build.py` is the base tower, `searchlight.py`, `lookout.py` and `effects.py` are the rest, `tiers.py` and `moves.py` hold the tables. The pictures use an NVIDIA card through OptiX, and `coast.py` borrows its scene helpers from `more-weapons`.
""")
print('README written')
