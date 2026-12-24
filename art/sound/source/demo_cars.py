"""The cars all do the same short drive: standing, three gears, boost, a jump with a landing, letting go, standing.
mix() is the recipe for the game. It writes engines.csv too, so the numbers exist only once."""
import csv, sys
import cars
import demo
import library
from core import *

BY = {e["name"]: e for e in library.LIST}
FADE = ((.24, .42), (.66, .90))                                    # Rpm where drive and full take over
CALM, OPEN = 1400, 9000                                            # low-pass in Hz without and with gas
QUIET = .55                                                        # volume without gas


def step(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def turn(name, speed):
    """Plays a loop at a changing speed."""
    x = load(library.files(BY[name])[0])
    k = np.cumsum(speed) % len(x)
    return np.interp(k, np.arange(len(x) + 1), np.append(x, x[0]))


def mix(car, rpm, load_, boost):
    """The three loops always run at the same explosions per second, so they never beat against each other."""
    f = cars.fires(car, rpm)
    a, b = step(rpm, *FADE[0]), step(rpm, *FADE[1])
    part = (np.sqrt(1 - a), np.sqrt(a * (1 - b)), np.sqrt(b))
    x = sum(turn(f"{car}_{s}_loop", f / cars.fires(car, cars.RPM[s])) * p for s, p in zip(cars.RPM, part))
    x = svf(x * (QUIET + (1 - QUIET) * load_), CALM * (OPEN / CALM) ** load_, .7)[0]
    return x + turn(f"{car}_boost_loop", np.ones(len(rpm))) * boost


def smooth(x, per_second=14):
    k = 1 - np.exp(-per_second / SR)
    return signal.lfilter([k], [1, k - 1], x, zi=[x[0] * (1 - k)])[0]


def revs(v, gears):
    """The game's own Rpm: it falls back with every gear. Cars without gears just follow the speed."""
    return .18 + (.5 * np.mod(np.minimum(v, .999) * gears, 1) if gears else .5 * np.minimum(v, 1)) + .32 * np.minimum(v, 1.2)


def drive(car):
    d = 13.5
    t = tline(d)
    v = np.interp(t, [0, 1.8, 6.2, 6.4, 8.4, 8.9, 9.9, 10.6, 12.2, d], [0, 0, .97, .97, 1.12, 1.12, 1.05, .9, 0, 0])      # speed, 1 is top speed
    gas = np.interp(t, [0, .6, .65, .8, .85, 1.75, 1.8, 8.9, 8.95, 9.9, 9.95, 10.7, 10.75, d], [0, 0, .8, .8, 0, 0, 1, 1, .8, .8, 1, 1, 0, 0])
    air = (t > 8.9) & (t < 9.9)
    rpm = np.where(air, .55 + .45 * gas, revs(v, cars.GEARS.get(car, 3)))
    rpm = smooth(np.clip(rpm + (v < .02) * gas * .5, 0, 1.35), 7)
    boost = smooth(((t > 6.3) & (t < 8.5)).astype(float), 10)
    load_ = smooth(gas * np.where(air, .4, 1))
    if car == "buggy":
        thump = np.zeros(len(t))
        thump[secs(9.9)] = .9
        return demo._engine(rpm, load_, boost, 0 * t, .5 * np.minimum(v, 1) ** 2, 0 * t, thump, SR) * db(demo.ENGINE_DB)
    x = mix(car, rpm, load_, boost)
    r = rng(car)

    def one(name, at, g=1.0):
        fs = library.files(BY[name])
        add(x, load(fs[r.integers(len(fs))]) * .84, at, g)
    one(f"{car}_boost_start", 6.3)
    one(f"{car}_land", 9.9, .9)
    if car == "monster_truck":
        one("monster_truck_weight", 9.9 + .24, .9)
        for at in (.85, 8.95, 10.8, 11.3): one("monster_truck_lid", at)
    if f"{car}_pop" in BY:
        for at in (.9, 8.55, 10.85): one(f"{car}_pop", at)
    if car == "tow_truck":
        for at in (2.6, 5.1, 10.9, 12.3): one("tow_truck_chain", at)
    return x


def table():
    with open(os.path.join(ROOT, "engines.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("Car,Prefix,FiresBase,FiresPerRpm,IdleRpm,DriveRpm,FullRpm,DriveFrom,DriveTo,FullFrom,FullTo,VolumeNoGas,LowPassNoGas,LowPassGas,Gears".split(","))
        for name, c in (("Motorcycle", "motorcycle"), ("MonsterTruck", "monster_truck"), ("TowTruck", "tow_truck"), ("IceCreamTruck", "ice_cream_truck"), ("ShoppingCart", "shopping_cart"),
                        ("Lawnmower", "lawnmower"), ("BumperCar", "bumper_car"), ("SwanBoat", "swan_boat"), ("Dragster", "dragster"), ("StretchLimo", "stretch_limo"),
                        ("SnowCat", "snow_cat"), ("PopcornHarvester", "popcorn_harvester"), ("RunawayPiano", "runaway_piano"), ("LostLuggage", "lost_luggage"), ("FlyingSaucer", "flying_saucer")):
            w.writerow([name, c, *cars.SPEED[c], *cars.RPM.values(), *FADE[0], *FADE[1], QUIET, CALM, OPEN, cars.GEARS.get(c, 3)])


def jingle():
    """24 s alone with the engine running, then 24 s with the battle music, the way you hear it in the game."""
    n = secs(48)
    x = load("effects/ice_cream_truck_jingle_loop.wav")[:n] * .84
    x = np.stack([x, x], axis=1)
    m = sum(demo.looped(f"music/music_battle_{k}.wav", n) for k in ("1_groove", "2_drive", "3_tune"))
    x += m * np.clip((tline(48) - 24) / .05, 0, 1)[:, None] + (load("effects/ice_cream_truck_idle_loop.wav")[np.arange(n) % secs(4)] * .84)[:, None]
    x[-secs(1.5):] *= np.linspace(1, 0, secs(1.5))[:, None]
    save("demo/demo_jingle.wav", limit(x * db(3), -1.5))


OLD, NEW = ("buggy", "monster_truck", "motorcycle", "tow_truck", "ice_cream_truck"), ("lawnmower", "bumper_car", "swan_boat", "dragster", "stretch_limo")


HOME = ("snow_cat", "popcorn_harvester", "runaway_piano", "lost_luggage", "flying_saucer")


def main(names, file):
    runs = {c: drive(c) for c in names}
    print(f"{'':16}{'standing':>10}{'driving':>9}{'boost':>7}{'landing':>9}   brightness in Hz: standing, driving, boost")
    pics = {}
    for c, x in runs.items():
        a = [x[secs(p):secs(q)] for p, q in ((1.0, 1.75), (2.2, 6.2), (6.6, 8.4), (9.85, 10.6))]
        f = []
        for y in a[:3]:
            q, p = signal.welch(y, SR, nperseg=8192)
            f.append((q * p).sum() / p.sum())
        print(f"{c:16}{integrated(a[0]):10.1f}{integrated(a[1]):9.1f}{integrated(a[2]):7.1f}{momentary(a[3]):9.1f}   " + " ".join(f"{h:6.0f}" for h in f))
        q, p = signal.welch(x[secs(2.2):secs(8.4)], SR, nperseg=8192)
        e = np.geomspace(50, 9000, 25)
        pics[c] = np.array([10 * np.log10(p[(q >= u) & (q < w)].mean() + 1e-14) for u, w in zip(e, e[1:])])
        pics[c] -= pics[c].max()
    print("how different two cars are, in dB per band (two takes of the same car: below 1.5)")
    for i, a in enumerate(names):
        print(f"{a:16}" + " ".join(f"{np.abs(np.maximum(pics[a], -40) - np.maximum(pics[b], -40)).mean():5.1f}" for b in names[:i]))
    out = np.concatenate([np.pad(x[:secs(13.2)] * np.clip((13.2 - tline(13.2)) / .4, 0, 1), (0, secs(.5))) for x in runs.values()])
    out = limit(np.stack([out, out], axis=1) * db(5), -1.5)
    if "save" in sys.argv: save(file, out)
    print(f"demo {len(out) / SR:.0f} s, {integrated(out):.1f} LUFS")


if __name__ == "__main__":
    quiet()
    table()
    if "home" in sys.argv: main(HOME, "demo/demo_homecars.wav"); sys.exit()
    if "new" not in sys.argv:
        main(OLD, "demo/demo_cars.wav")
        if "save" in sys.argv: jingle()
    main(NEW, "demo/demo_newcars.wav")
