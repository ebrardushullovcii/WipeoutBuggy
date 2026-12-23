"""One minute of a map: its background, then the five layers of its battle music opening one by one, on the bar like in the game.

python demo_redwater.py          Redwater
python demo_redwater.py dam      the giant dam"""
import sys
import demo
from core import *

BAR = 1.5


def main(place="redwater"):
    lead, d = 4.0, 60.0
    n = secs(lead + d + 1.5)
    a = secs(lead)
    wind = demo.looped(f"effects/{place}_loop.wav", n)
    x = np.stack([wind, np.roll(wind, secs(23))], axis=1) * db(3)
    t = np.arange(n - a) / SR
    for name, on in (("1_groove", 0), ("2_drive", 4), ("3_tune", 8), ("4_wild", 24), ("5_boss", 32)):
        y = demo.looped(f"music/music_{place}_{name}.wav", n - a)
        g = np.clip((t - on * BAR) / .05 + (on == 0), 0, 1) * np.clip((d - t) / .06, 0, 1)
        x[a:] += y * g[:, None]
        print(f"{name:10} from {lead + on * BAR:.0f} s: {integrated(x[a + secs(on * BAR):a + secs(on * BAR + 6)]):.1f} LUFS with everything before it")
    x[-secs(1.2):] *= np.linspace(1, 0, secs(1.2))[:, None]
    x = limit(x * db(-15 - integrated(x)), -1.2)
    save(f"demo/demo_{place}.wav", x)
    print(f"demo {len(x) / SR:.0f} s, peak {true_peak(x):.1f}")


if __name__ == "__main__":
    quiet()
    main(*sys.argv[1:2])
