"""Writes the tables of README.md from parts.json, so they can't be wrong.   python readme.py"""
import json,os
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));J=json.load(open(D+'/parts.json'));M=json.load(open(D+'/moves.json'))['moves'];s=open(D+'/README.md').read()
def put(tag,t):
 global s
 a,b='<!-- %s -->'%tag,'<!-- /%s -->'%tag;i=s.index(a)+len(a);j=s.index(b);s=s[:i]+'\n'+t+'\n'+s[j:]
L={'stunt_show':['Springy ramp: arrows on fat red springs, and the ramp lies on springs too','Score cards: a crab gives a 10, a pelican a 6','**Ring of fire:** a burning hoop around the gate, a cape and a stunt helmet','Ooooh!: a grandstand on her back','Stunt team: buggies on both arms and one driving down her tail','**Perfect Ten:** two more hoops, a glowing 10 and fireworks from her ears'],
 'kickboxer':['Better aim: a golden telescope, longer than the kid','Heavy coconuts: a slingshot like a tree fork and a net of coconuts','**Bowling kick:** one leg becomes a spring with a giant red shoe, cocked in the air. Two bowling pins on her back','One-two: the other leg gets a spring and a blue shoe','Heavy bowling: iron toecaps with studs and a champion\'s belt','**Golden Boot:** a huge golden boot with wings and a flame. The kid wears a small one as a hat']}
c=lambda l:', '.join('`%s`'%n for n in l) or '-'
for k in L:put(k,'| Tier | Looks like | Show | Hide |\n|---|---|---|---|\n'+'\n'.join('| %d | %s | %s | %s |'%(i+1,L[k][i],c(J[k][str(i+1)]['show']),c(J[k][str(i+1)]['hide'])) for i in range(6)))
T=J['triangles'];f=lambda k:'| '+' | '.join('{:,}'.format(n) for n in T[k])+' |'
put('triangles','| Build | Full | LOD1 | LOD2 |\n|---|---:|---:|---:|\n'+'\n'.join('| %s %s'%(n,f(k)) for n,k in(('Base','0,0'),('Stunt show 3','3,0'),('Stunt show 6','6,0'),('Kickboxer 3','0,3'),('Kickboxer 6','0,6'),('Kickboxer 6 + Stunt show 2','2,6'),('**Heaviest: Stunt show 6 + Kickboxer 2**','6,2'))))
W=dict(idle='Breathes, talks, blinks. Loops',shoot='The kid lets go, grabs the next coconut from the pouch and pulls back',kick='The left leg swings and the spring shoots out. Before Kickboxer 3 the plain leg swings',one_two='From Kickboxer 4: she sits back on her tail and kicks with both feet',cover_eyes='After a bad landing: hand over her eyes, ears down, then one careful peek',score='Holds up a card',knocked_out='Goes limp, ears hanging, and the kid ducks into the pouch. Stays in the last pose. Play it backwards to get up')
put('moves','| Move | Seconds | What happens | Events |\n|---|---:|---|---|\n'+'\n'.join('| `%s` | %.1f | %s | %s |'%(n,m['seconds'],W[n],', '.join('`%s` %.2f'%q for q in m.get('events',{}).items()) or '-') for n,m in M.items()))
open(D+'/README.md','w').write(s);print('README ok')
