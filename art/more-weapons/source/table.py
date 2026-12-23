# Prints the table of all parts and places for the README from ../places.json. Plain Python
import json,os
P=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/../places.json'))['parts']
def f(q):x,y,z=q['at'];t=q['turn_z'];return '%s<br>(%g, %g, %g)%s'%(q['name'],x,y,z,', turned %g°'%t if t else '')
print('| Weapon | Part | First | Second | Third | Fourth |\n|---|---|---|---|---|---|')
for n,p in P.items():q=p['places'];print('| %s | `%s` | %s |'%(p['weapon'],n,' | '.join(f(q[i]) if i<len(q) else '–' for i in range(4))))
