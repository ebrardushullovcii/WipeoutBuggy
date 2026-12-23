"""24 seconds of each map's second piece: bars 9 to 24 or so, with the layers coming in one after the other."""
from core import *

BAR = 1.5


def main():
    out = []
    for w, first in (("battle", 8), ("redwater", 8), ("dam", 8)):
        a, l = secs(first * BAR), secs(16 * BAR)
        t = np.arange(l) / SR
        y = np.zeros((l, 2))
        for name, on in (("1_groove", 0), ("2_drive", 2), ("3_tune", 4), ("4_wild", 8), ("5_boss", 12)):
            y += load(f"music/music_{w}_b_{name}.wav")[a:a + l] * np.clip((t - on * BAR) / .05 + (on == 0), 0, 1)[:, None]
        out.append(y * np.clip((l / SR - t) / .06, 0, 1)[:, None])
    y = np.concatenate(out)
    y[-secs(1.5):] *= np.linspace(1, 0, secs(1.5))[:, None]
    y = limit(y * db(-15 - integrated(y)), -1.2)
    print(f"{len(y) / SR:.0f} s, {integrated(y):.1f} LUFS, peak {true_peak(y):.1f}")
    save("demo/demo_second.wav", y)


if __name__ == "__main__":
    quiet()
    main()
