"""Write ../README.md from parts.json so the tables always match the files. python readme.py"""
import json,os
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));J=json.load(open(D+'/parts.json'))
T=J['triangles'];S=lambda a:', '.join('`'+x[3:]+'`' for x in a) or '-'
def tris(h,t):
    on=set(J['core'])
    for k in[f'H{i+1}' for i in range(h)]+[f'T{i+1}' for i in range(t)]:on|=set(J['tiers'][k]['show']);on-=set(J['tiers'][k]['hide'])
    return sum(T[n] for n in on)
WHAT={'H1':('Longer reach','A telescoping nozzle grows out of the fan'),'H2':('Stronger push','Two hot-rod engines with exhaust flames, seven red blades'),
'H3':('Lifts small surfers','BIG CHANGE: opens a huge toothy jaw, two counter-rotating fans, a ring of flaps, a ball and a board floating on air'),
'H4':('Sends out a tornado','A tornado spins on top of his head'),'H5':('Two tornadoes that chase crowds','Two tornadoes with hungry faces'),
'H6':('Category 6','BIG CHANGE: storm-dark metal and steel fangs, hypnotised eyes, and a hurricane overhead full of stolen beach gear'),
'T1':("Fills the car's boost",'Two tall glowing boost tanks'),'T2':('Much higher jumps','His neck becomes a giant spring, with springs and up arrows beside him'),
'T3':('Pulls flyers down','BIG CHANGE: a giant gramophone horn with a down arrow, two side horns, anchors and a snagged kite'),
'T4':('Wind tunnel','The base becomes a tunnel the buggy drives through'),'T5':('Nearby towers reach farther','Four arms with big pinwheels, arrows and signal waves'),
'T6':('Flying Circus','BIG CHANGE: a big-top carousel of flying buggies, triplane wings, light bulbs and bunting')}
rows='\n'.join(f"| {k} | {WHAT[k][0]} | {WHAT[k][1]} | {S(v['show'])} | {S(v['hide'])} |" for k,v in J['tiers'].items())
mv='\n'.join(f"| `{n}` | {a} |" for n,a in J['moves'].items())
cnt='\n'.join(f"| {i} | {tris(i,0):,} | {tris(i,2):,} | {tris(0,i):,} | {tris(2,i):,} |" for i in range(1,7))
open(D+'/README.md','w',encoding='utf-8').write(f"""# Gusto 03, the giant fan

A vain old showman with a huge moustache, flying goggles and a scarf. The water cannon is grumpy; Gusto is smug.

15.0 m tall, on a 7.9 x 7.9 m base. Base tower {tris(0,0):,} triangles, heaviest legal combination {max(tris(h,t) for h in range(7) for t in range(7) if min(h,t)<=2):,}.
Metres, Z up in Blender, front is -Y, origin at the centre of the base on the ground.

## Files

- `giant-fan.blend`: base tower and every upgrade part, in three collections. It opens showing the base tower only.
- `giant-fan.glb`: the same 60 parts, all visible. Not in git; rebuild it with `save.py`.
- `parts.json`: the tables below in a form a script can read.

## Which parts each tier shows and hides

Names are `GF_<path><tier>_<Part>`; parts without a tier belong to the base tower. The `GF_` prefix is left out below.

Start with the base parts, then apply every tier the tower owns, Hurricane first, then Tailwind, each from 1 upwards. For each tier, show its parts, then hide the ones listed.
One path can go to 6, the other to 2 at most.

**One extra step:** from Tailwind 2 upwards, move `GF_Yaw` from {J['yaw_z']} m to {J['yaw_z_tailwind2']} m high. That puts his head on top of the spring.

Base parts: {S(J['core'])}

| Tier | Does | Looks like | Show | Hide |
|---|---|---|---|---|
{rows}

## Moving parts

`GF_Base` holds everything. `GF_Yaw` turns, `GF_Tilt` nods inside it, and all head parts sit under `GF_Tilt`. Each origin is on the real pivot. Axes are Blender's.

| Part | Movement |
|---|---|
{mv}

The two `H5_Face` parts are separate from their tornadoes so the faces can stay still while the tornadoes spin.

## Triangles

| Tier | Hurricane | with Tailwind 2 | Tailwind | with Hurricane 2 |
|---|---|---|---|---|
{cnt}

## Materials

Five: `Gusto_Enamel` (4K paint, 2K roughness and metal), `Gusto_Signs` (2K) and three plain glow colours. The main paint swatches are the water cannon's own. All textures are packed.

## Good to know

- The head is wider than the building square. With the head level it reaches 5.5 m from the centre on the base tower and 6.1 to 6.8 m on the bigger tiers. Nodding forward pushes the tall tiers 2 to 3 m further. It is all high up, but two neighbouring towers can touch.
- The upgrades also make him taller: up to 19.6 m on Hurricane and 22.5 m on Tailwind.
- Tailwind 5 and 6 arms stick out about half a metre past the 8 m square, nearly 5 m above the ground.
- There is no animation, collision mesh or lower-detail version yet.

## Rebuild

From `source`, on Windows with Blender 5.3 and Python with Pillow and NumPy (the signs use the open fonts in `art/lettering.py`):

```sh
blender -b --factory-startup -P extract.py     # borrow the water cannon's paint
python paint.py                                # paint the textures
blender -b --factory-startup -P save.py        # write the blend, glb and parts.json
blender -b --factory-startup -P verify.py      # reopen both and compare
python readme.py
blender -b --factory-startup -P check.py -- sweep-0     # also sweep-1, spin, mix, mesh
blender -b --factory-startup -P shots.py -- 100 48 ../renders hero   # also action, top, path-h, path-t
```

`tower.py` is the base tower, `upgrades.py` the upgrades, `lib.py` the mesh helpers, `stage.py` the beach. The renders use an NVIDIA card through OptiX.
""")
