"""Flat art for the airport's goose, with the drawing tools of ../../car-hunters/source/flat_paint.py. Pictures have their bottom at v = 0. python goose_paint.py      needs Pillow"""
import os; HERE = os.path.dirname(os.path.abspath(__file__)); THERE = os.path.join(HERE, '../../car-hunters/source/flat_paint.py')
t = open(THERE, encoding='utf8').read(); t = t[:t.index('# ---- desert.')]; __file__ = os.path.join(HERE, 'goose_paint.py'); exec(compile(t, 'flat paint', 'exec'))
WHITE, NAVY, BLUE, RED, YELLOW, ORANGE, SILVER, INK = '#fffaf0', '#16264f', '#1f5fd6', '#e0202a', '#ffd21f', '#ff7a14', '#eef4f8', '#1d2440'

# The boarding pass on its back: u from the chest to the tail, v from the hem up to the spine, the same for both flanks. The wings cover the upper half
i, d = new(768, 384, WHITE); rect(d, 0, 0, 768, 132, BLUE); rect(d, 0, 132, 768, 142, YELLOW); text(d, 384, 84, 'BOARDING PASS', 60, WHITE, 640); rect(d, 0, 366, 768, 384, BLUE)
x = 30; random.seed(9)
while x < 132: w = random.choice((3, 5, 9)); rect(d, x, 170, x + w, 340, INK); x += w + random.choice((4, 6, 8))
for y in range(150, 366, 22): rect(d, 154, y, 160, y + 12, '#b9b2a0')      # tear here
text(d, 262, 256, 'SEAT', 84, NAVY, 180); text(d, 540, 256, '1A', 250, RED, 370); save(i, 'pass-airport')
i, d = new(256, 384, WHITE); rect(d, 0, 0, 256, 84, BLUE); ell(d, 128, 40, 17, 17, INK); text(d, 128, 132, 'GOOSE', 80, NAVY, 216); text(d, 128, 196, 'WINDOW', 60, NAVY, 216); text(d, 128, 246, 'SEAT', 60, NAVY, 200); x = 28
while x < 222: w = random.choice((4, 6, 10)); rect(d, x, 290, x + w, 360, INK); x += w + random.choice((4, 7))
save(i, 'tag-airport')
i, d = new(512, 512, RED); text(d, 256, 226, 'STOP', 200, WHITE, 440); text(d, 256, 356, 'PLANES TOO', 64, YELLOW, 330); save(i, 'stop-airport')
i, d = new(64, 512, WHITE); [rect(d, 0, y, 64, y + 42, RED) for y in range(0, 512, 85)]; save(i, 'pole-airport')
i, d = new(256, 256, '#ff6a14'); rect(d, 0, 60, 256, 100, WHITE); rect(d, 0, 146, 256, 200, WHITE); save(i, 'cone-airport')
i, d = new(256, 256, ORANGE); [(rect(d, x - 17, 0, x + 17, 256, YELLOW), rect(d, x - 10, 0, x + 10, 256, SILVER)) for x in (84, 172)]; rect(d, 0, 158, 256, 204, YELLOW); rect(d, 0, 168, 256, 194, SILVER); rect(d, 126, 0, 130, 256, NAVY); save(i, 'vest-airport')      # u = 0.5 is the front
i, d = new(256, 256, '#ffe9c4'); text(d, 128, 104, 'HAND', 60, BLUE, 140); text(d, 128, 156, 'LUGGAGE', 50, BLUE, 150); save(i, 'egg-airport')
