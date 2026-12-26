"""One newer map: 36 seconds of each of its two pieces, with the layers coming in one after the other the way a fight opens them.
Run it with the map: demo_places.py ship"""
import sys
from core import *

BAR = 1.5
FROM = (("1_groove", 0), ("2_drive", 4), ("3_tune", 8), ("4_wild", 16), ("5_boss", 20))


def piece(name, bars=24):
    n = secs(bars * BAR)
    t = np.arange(n) / SR
    y = sum(load(f"music/music_{name}_{l}.wav")[:n] * (np.clip((t - on * BAR) / .05, 0, 1) if on else np.ones(n))[:, None] for l, on in FROM)
    return y * np.clip((n / SR - t) / .06, 0, 1)[:, None]


if __name__ == "__main__":
    quiet()
    for w in sys.argv[1:]:
        y = np.concatenate([piece(w), piece(w + "_b")])
        y[-secs(1.5):] *= np.linspace(1, 0, secs(1.5))[:, None]
        y = limit(y * db(-15 - integrated(y)), -1.2)
        save(f"demo/demo_music_{w}.wav", y)
        print(f"{w}: {len(y) / SR:.0f} s, {integrated(y):.1f} LUFS, peak {true_peak(y):.1f}")
