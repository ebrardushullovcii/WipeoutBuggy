"""All ten drivers in a row: start, jump, ouch, win. No music, so you can hear who is who."""
from core import *
import drivers, effects

if __name__ == "__main__":
    quiet()
    by = {e["name"]: e for e in effects.LIST}
    x = np.zeros(secs(5.0 * len(drivers.WHO) + 1))
    for k, who in enumerate(drivers.WHO):
        at = 5.0 * k + .15
        for q, m in enumerate(("start", "jump", "ouch", "win")):
            y = load(effects.files(by[f"{who}_{m}"])[k % 2])
            add(x, y, at)
            at += len(y) / SR * .86 + .05
        print(f"{who:18} ends at {at:.1f} s of {5 * k + 5}")
    x = np.stack([x, x], axis=1)
    x = limit(x * db(-16 - integrated(x)), -1.2)
    save("demo/demo_drivers.wav", x)
