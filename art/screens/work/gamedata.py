# Reads prices and garage points from the game's data folder into js/gamedata.js. Run it after a change there: python3 work/gamedata.py
import csv,json,os
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));D=os.path.join(A,'../../data')
R=lambda n:list(csv.DictReader(open(f'{D}/{n}.csv',encoding='utf-8')))
kebab=lambda n:''.join('-'+c.lower() if c.isupper() and i else c.lower() for i,c in enumerate(n))
up={}
for r in R('garage_upgrades'):up.setdefault(kebab(r['Car']),{}).setdefault(r['Part'].lower(),[]).append([int(r['Cost']),r['What']])
G=dict(cars={kebab(r['Name']):int(r['UnlockCost']) for r in R('cars')},upgrades=up,points={r['Name']:int(r['Points']) for r in R('garage_points')},difficulty={r['Name']:float(r['GaragePoints']) for r in R('difficulties')})
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
open(A+'/js/gamedata.js','w',encoding='utf-8').write('/* Made by work/gamedata.py from the CSV files in the data folder of the game. Do not edit. */\nconst GAME='+'{\n'+',\n'.join('%s:%s'%(k,J(v)) for k,v in G.items())+'};\n'+'''/* garage points of a round and of a race, by the rules in data/README.md */
function roundPoints({waves,won,first,endless=0,dif='Medium'}){const p=GAME.points;return Math.round(GAME.difficulty[dif]*((waves?p.RoundPlayed:0)+p.WaveCleared*Math.min(15,waves)+(waves>=8?p.MidBoss:0)+(won?p.EndBoss+p.Win:0)+(first?p.FirstWinOnMap:0)+p.EndlessWave*endless+p.EndlessEveryFive*Math.floor(endless/5)))}
function racePoints({hits,won,first}){const p=GAME.points;return p.RaceFinish+p.RaceStyleHit*Math.min(hits,p.RaceMostStyleHits)+(won?p.RaceWin:0)+(first?p.RaceFirstWin:0)}
''')
print(G['cars'])
