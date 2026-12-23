"""The ship's own 15 waves: data/waves.csv and data/wave_scaling.csv, with the same columns as the game's tables. hook_in.py adds them, game_data.py tests with them.
python source/waves.py          Plain Python, nothing to install.

The idea: a slow crowd that wins because it's so many. Compared with the coast there are about half as many surfers again, in bigger groups and with less
health each. Crowd carriers and tower breakers walk with them. The fast ones that chase the car stay rare. Kites grow towards the end, because the last boss is one.
First numbers, not balanced."""
import csv
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / 'data'; MODE = 'Ship'
# roads open, health, damage, XP, chests, what the sign says, and who comes: (enemy, how many, group size, from second, over seconds)
WAVES = [
 (1, .38, .433, .3, 1, 'All aboard. One gangway', [('Surfer', 84, 11, 0, 22)]),
 (1, .46, .433, .3, 1, 'More passengers without a ticket', [('Surfer', 140, 14, 0, 28)]),
 (1, .85, .65, .35, 1, 'First tower breakers', [('Surfer', 135, 14, 0, 30), ('TowerBreaker', 2, 1, 14, 6)]),
 (2, 1.35, .867, .45, 2, 'A second gangway. Nobody checks tickets there either', [('Surfer', 140, 12, 0, 32), ('TowerBreaker', 4, 1, 12, 12)]),
 (2, 2.2, 1.35, .6, 1, 'Nine kids in one captain\'s coat', [('Surfer', 125, 12, 0, 33), ('CrowdCarrier', 4, 1, 8, 20)]),
 (2, 2.6, 1.4, .6, 2, 'First kite surfers', [('Surfer', 165, 13, 0, 36), ('KiteSurfer', 5, 1, 12, 16), ('TowerBreaker', 4, 1, 16, 12)]),
 (3, 2.9, 1.46, .6, 2, 'A third gangway and the first car hunters', [('Surfer', 200, 14, 0, 38), ('CarHunter', 5, 1, 16, 14), ('CrowdCarrier', 6, 1, 6, 26)]),
 (3, 3, 1.5, .6, 2, 'Halfway boss. He takes a gangway for a diving board', [('MidBoss', 1, 1, 6, 1), ('Surfer', 210, 14, 0, 40)]),
 (3, 5, 1.56, .6, 2, 'Something white on the horizon. It gets bigger', [('Surfer', 260, 16, 0, 42), ('KiteSurfer', 10, 2, 8, 26), ('TowerBreaker', 7, 1, 14, 22)]),
 (3, 7, 1.62, .6, 3, 'The Ice Cube. We are unsinkable', [('Surfer', 310, 18, 0, 44), ('CrowdCarrier', 12, 1, 6, 30), ('TowerBreaker', 8, 2, 12, 24)]),
 (4, 9.5, 1.68, .6, 2, 'A calmer moment and the fourth gangway', [('Surfer', 280, 15, 0, 48), ('CarHunter', 9, 2, 16, 22)]),
 (4, 13, 1.74, .6, 2, 'The buffet is open', [('Surfer', 420, 20, 0, 48), ('CrowdCarrier', 20, 2, 6, 34), ('TowerBreaker', 12, 2, 12, 28)]),
 (4, 17, 1.8, .6, 2, 'Napkins in the sky', [('Surfer', 480, 20, 0, 50), ('KiteSurfer', 20, 4, 8, 34), ('CarHunter', 12, 2, 16, 26)]),
 (4, 22, 1.86, .6, 3, 'Everybody on deck', [('Surfer', 540, 22, 0, 54), ('CrowdCarrier', 24, 2, 6, 38), ('TowerBreaker', 16, 2, 12, 32), ('KiteSurfer', 9, 3, 26, 18)]),
 (4, 27, 1.95, .6, 3, 'The kite captain finally has a ship', [('EndBoss', 1, 1, 15, 1), ('Surfer', 520, 21, 0, 60), ('CrowdCarrier', 16, 2, 10, 42), ('KiteSurfer', 14, 2, 18, 34), ('TowerBreaker', 10, 2, 22, 28)])]
def write(name, head, rows):
    with open(OUT / (name + '.csv'), 'w', encoding='utf8', newline='') as f: w = csv.writer(f, lineterminator='\n'); w.writerow(head.split(',')); w.writerows(rows)
def main():
    OUT.mkdir(exist_ok=True)
    write('wave_scaling', 'Name,Mode,Wave,RoadsOpen,HealthMultiplier,DamageMultiplier,XpMultiplier,MapChests,StartingWeaponLevel,Theme', [('S%02d' % n, MODE, n, *w[:5], 0, w[5]) for n, w in enumerate(WAVES, 1)])
    write('waves', 'Name,Mode,Wave,Enemy,Count,GroupSize,Road,StartSecond,OverSeconds', [('S%02d_%s' % (n, e), MODE, n, e, k, g, 1 if 'Boss' in e else 0, at, over) for n, w in enumerate(WAVES, 1) for e, k, g, at, over in w[6]])
    print('%d waves, %d surfers and %d others' % (len(WAVES), sum(x[1] for w in WAVES for x in w[6] if x[0] == 'Surfer'), sum(x[1] for w in WAVES for x in w[6] if x[0] != 'Surfer')))
if __name__ == '__main__': main()
