"""One save from zero to the end: every map, every race and the last map's end, in a row, on one save folder.

    python3 harness/journey.py                    the game as its tables are, whatever FirstHour in data/rules.csv says
    python3 harness/journey.py --first-hour       with the gentler first hour switched on
    python3 harness/journey.py --no-first-hour    with it switched off
    python3 harness/journey.py --out work/journey --tries 4

Every round and every race is a start of its own, so the save is read from its files each time, the way it is after the game was closed.
A round starts from the save like the menus start it (garage, towers, difficulty), is paid like they pay it, and is kept between waves like they keep it.
A race is driven by the game's robot and counts as the player's own, like in the game's -RaceTrip: in the car from the garage, paid into the save, and the first win opens the next map. What this can't play is at the end of docs/harness.md, "One save from zero".
"""
import argparse, csv, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

import harness, mixes, scenario

REPO = harness.REPO
ORDER = [r["Name"] for r in csv.DictReader(open(REPO / "data" / "maps.csv", encoding="utf-8-sig"))]
RACE_TO = {r["OpensMap"]: r["Name"] for r in csv.DictReader(open(REPO / "data" / "race_tracks.csv", encoding="utf-8-sig"))}
UNLOCKS = list(csv.DictReader(open(REPO / "data" / "unlocks.csv", encoding="utf-8-sig")))
CARRIES = ["points", "stars", "rounds", "spots", "stickers", "stars_on", "maps", "races_open", "races_won", "towers", "garage", "drivers", "hats"]


class Trip:
    def __init__(self, out, first_hour, tries, who="average", shop="upgrades", start=None, medium=1, seed=0):
        self.out, self.first_hour, self.tries, self.who, self.shop = Path(out).resolve(), first_hour, tries, who, shop
        self.hours = 0.0
        shutil.rmtree(self.out, ignore_errors=True)
        self.save = self.out / "save"
        self.save.mkdir(parents=True)
        self.start, self.medium = start, medium
        if start:
            shutil.copy(Path(start) / "Profile.json", self.save / "Profile.json")
        self.steps, self.wrong, self.notes, self.last, self.no = [], [], [], None, seed
        self.files = {}
        # The switch is set either way, so both trips do what they say whatever the table ships with. None leaves the table alone.
        rules = (REPO / "data" / "rules.csv").read_text(encoding="utf-8-sig")
        row = re.search(r"\nFirstHour,([01]),", rules)
        assert row, "data/rules.csv has no FirstHour row with 0 or 1"
        ships = row.group(1) == "1"
        if first_hour is None:
            self.first_hour = first_hour = ships
        elif first_hour != ships:
            self.files = {"rules.csv": rules.replace(row.group(0), f"\nFirstHour,{int(first_hour)},")}
        self.ships = ships
        self.data = REPO / "data"
        if self.files:
            self.data = self.out / "data"
            shutil.copytree(REPO / "data", self.data)
            for f, text in self.files.items():
                (self.data / f).write_text(text, encoding="utf-8")
        self.player = scenario.parse(f"name: x\nmap: Coast\nrounds: 1\n\n[a]\ndifficulty: Easy\nplayer: {'planner' if who == 'good' else 'average'}\n", "x")["jobs"][0]
        self.things = mixes.Things(scenario.Tables()) if who in ("good", "average-four") else None
        self.skip = []

    # ---- what went wrong, and what is only worth knowing
    def bad(self, text):
        self.wrong.append(f"step {self.no}: {text}")
        print("   WRONG:", text, flush=True)

    def note(self, text):
        self.notes.append(f"step {self.no}: {text}")

    def profile(self):
        return json.loads((self.save / "Profile.json").read_text(encoding="utf-8")) if (self.save / "Profile.json").exists() else {}

    def carried(self, before):
        """The save a step finds is the save the step before it left."""
        if self.last is None:
            return
        for k in CARRIES:
            if (sorted(before.get(k)) if k == "races_won" else before.get(k)) != (sorted(self.last.get(k)) if k == "races_won" else self.last.get(k)):
                self.bad(f"the save didn't carry on: {k} was {self.last.get(k)} after the last step and is {before.get(k)} now")

    def owed(self, facts, at_end=False):
        """Everything the stars have opened by now is there. With the first hour on it comes a few at a time, so only the end counts."""
        if self.first_hour and not at_end:
            return
        for r in UNLOCKS:
            if r["Needs"] != "Stars" or int(r["Amount"]) > facts["stars"]:
                continue
            if r["Kind"] == "TowerSpot" and facts["spots"] < int(r["Unlocks"]):
                self.bad(f"{facts['stars']} stars, but tower spot {r['Unlocks']} (takes {r['Amount']}) isn't open")
            if r["Kind"] == "Tower" and r["Unlocks"] in self.ready and r["Unlocks"] not in facts["towers"]:
                self.bad(f"{facts['stars']} stars, but the tower {r['Unlocks']} (takes {r['Amount']}) isn't open")

    # ---- one round
    def round(self, where, difficulty, **more):
        self.no += 1
        folder = self.out / f"{self.no:02d}-{where}-{difficulty}"
        folder.mkdir()
        job = {"name": "journey", "journey": True, "shop": self.shop, "difficulty": difficulty, "map": where, "switches": f"-Waves=Normal -ProfileDir={self.save}", "last_wave": 0, "garage": 1,
               "fast": True, "style": self.player["style"], "player": self.player["player"], "first": [], "then": [], "files": self.files, "seeds": [self.no], "workers": 1, **more}
        if self.things:
            # A player who chooses: the four towers and the way to play of the big count's good setup or of its average player (mixes.py), as far as the save has them.
            mx = mixes.mix("good" if self.who == "good" else "average", self.no, self.things)
            job.update(player=mixes.orders(mx, self.no)["player"], towers=mx["kinds"])
        (folder / "job.json").write_text(json.dumps(job), encoding="utf-8")
        start = time.time()
        r = subprocess.run([str(harness.BUILD / "play"), "job", str(REPO), str(harness.maps()), str(folder / "job.json"), str(folder)], capture_output=True, text=True, env={**os.environ, "HARNESS_LOG": "0"})
        f = folder / f"{self.no}.json"
        row = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        trip = row.get("journey") or {}
        step = {"no": self.no, "kind": "round", "map": where, "difficulty": difficulty, "result": row.get("result", "crashed"), "wave": row.get("wave"), "notes": row.get("notes", []), "took": round(time.time() - start), **{k: v for k, v in more.items()}, "journey": trip}
        self.steps.append(step)
        f.unlink(missing_ok=True)  # every wave of it, tens of megabytes over a whole trip
        (folder / "step.json").write_text(json.dumps(step, indent=1), encoding="utf-8")
        before, after, paid = trip.get("before"), trip.get("after"), trip.get("paid", [])
        print(f"{self.no:3d} {where:8s} {difficulty:6s} {'continued ' if more.get('continue') else ''}{step['result']:12s} wave {step['wave']}  paid {[p['points'] for p in paid]}  "
              f"{after['points'] if after else '?'} points, {after['stars'] if after else '?'} stars, opened {[o for p in paid for o in p['opened']]}  ({step['took']} s)", flush=True)
        if r.returncode not in (0, 1) or not row:
            self.bad(f"the round on {where} didn't run: {r.stderr[-300:]}")
            return step
        if before:
            self.carried(before)
        if not trip.get("open", False):
            self.bad(f"{where} isn't open in this save, so the round can't start")
            return step
        if not after:
            self.bad(f"the round on {where} never began: {step['notes']}")
            return step
        self.last = after
        if more.get("close_at"):
            if not trip.get("closed"):
                self.bad(f"the round on {where} couldn't be kept when the game closed at wave {trip.get('closed_at')}")
            if paid or after["rounds"] != before["rounds"]:
                self.bad("a round that only waits was paid or counted")
            if not after["round_waits"]:
                self.bad("after closing between two waves no round waits under Continue")
            return step
        if more.get("continue") and trip.get("went_on_at") != more.get("expect_wave"):
            self.bad(f"the round went on at wave {trip.get('went_on_at')}, and it was closed at wave {more.get('expect_wave')}")
        want = 2 if more.get("endless") and any(p["for"] == "round" for p in paid) else 1
        if len(paid) != want:
            self.bad(f"the round on {where} was paid {len(paid)} times: {paid}")
        if paid and paid[-1]["has"] != after["points"]:
            self.bad(f"the points on the results ({paid[-1]['has']}) aren't the points in the save ({after['points']})")
        if after["rounds"] != before["rounds"] + 1 and not more.get("endless"):
            self.bad(f"rounds played went from {before['rounds']} to {after['rounds']}")
        if after["round_waits"]:
            self.bad("the round is over and paid, and still waits under Continue")
        spent = sum(int(b.rsplit(" ", 1)[1]) for b in trip.get("bought", []))
        earned = sum(p["points"] for p in paid)
        if after["points"] < before["points"] - spent + earned:
            self.bad(f"points were lost: {before['points']} - {spent} in the garage + {earned} for the round is more than {after['points']}")
        # A tower found on the map in an earlier round comes along on top of the ones picked.
        if not trip.get("short") and not more.get("continue") and not set(after["picked"]) <= set(trip.get("round_towers", [])):
            self.bad(f"the round's towers {trip.get('round_towers')} aren't the ones picked {after['picked']}")
        if before and after:
            new = [o for p in paid for o in p["opened"]] + [f"{c} car" for c in after.get("cars", []) if c not in before.get("cars", [])] + [f"sticker" for _ in range(after["stickers"] - before["stickers"])]
            for kind in ("drivers", "hats"):
                new.extend(f"{kind}: {item}" for item in after[kind] if item not in before[kind])
            step["new"] = new + ([f"first win on {where}"] if any(p["first_win"] for p in paid) else [])
            step["seconds"] = after.get("seconds", 0) - before.get("seconds", 0)
            step["earned"] = after.get("earned")
            self.hours += step["seconds"] / 3600
        won = any(p["won"] and p["for"] == "round" and not p["short"] for p in paid)
        if won:
            if not after["stars_on"][where] & 1:
                self.bad(f"won {where} and it has no star")
            nxt = ORDER[ORDER.index(where) + 1] if ORDER.index(where) + 1 < len(ORDER) else None
            if nxt and nxt not in after["races_open"] and nxt not in after["maps"]:
                self.bad(f"won {where}, and the race to {nxt} isn't open")
        self.owed(after)
        return step

    # ---- one race
    def race(self, to, who):
        self.no += 1
        name = RACE_TO[to]
        saved = self.out / f"{self.no:02d}-race-{name}"
        had = self.profile()
        if self.last is not None and to not in self.last["races_open"]:
            self.bad(f"the race to {to} isn't open, so nobody could start it from the menu")
        start = time.time()
        r = subprocess.run([str(harness.BUILD / "play"), str(REPO), str(harness.maps()), name, "-RaceTest=1", f"-RacePlayer={who}", f"-RaceSeed={self.no}", "-RaceTag=race", "-RacePays", f"-ProfileDir={self.save}", f"-DataDir={self.data}"],
                           env={**os.environ, "HARNESS_SAVED": str(saved), "HARNESS_SECONDS": "900", "HARNESS_LOG": "0"}, capture_output=True, text=True)
        f = saved / "RaceTests" / "race.json"
        races = json.loads(f.read_text(encoding="utf-8"))["races"] if f.exists() else []
        has = self.profile()
        game = re.search(r"then ([0-9.]+) s of the game", r.stdout)
        step = {"no": self.no, "kind": "race", "seconds": float(game.group(1)) if game else 0, "earned": has.get("totals", {}).get("pointsEarned"), "race": name, "to": to, "who": who, "place": races[0]["player_place"] if races else None, "sign": races[0].get("garage") if races else None,
                "points": [had.get("points"), has.get("points")], "opened": to in has.get("unlocked", {}).get("maps", []), "took": round(time.time() - start)}
        self.steps.append(step)
        print(f"{self.no:3d} race {name:18s} {who:8s} place {step['place']}  {step['points'][0]} to {step['points'][1]} points, {to} {'open' if step['opened'] else 'still locked'}  ({step['took']} s)", flush=True)
        self.hours += step["seconds"] / 3600
        step["new"] = [f"{to} opens"] if step["opened"] and to not in had.get("unlocked", {}).get("maps", []) else []
        if not races:
            self.bad(f"the race {name} didn't finish: {r.stderr[-300:]}")
            return step
        won = step["place"] == 1 and name in has.get("racesWon", [])
        if won:
            route = json.loads((harness.maps() / f"{name}.json").read_text(encoding="utf-8"))["route"]
            record = name + ("Long" if "longer" in route else "")
            file = self.save / f"{record}.txt"
            if not file.exists() or not 0 < float(file.read_text(encoding="utf-8")) <= 86400:
                self.bad(f"won {name} but no valid time for the track driven")
        if step["points"][1] - step["points"][0] != step["sign"]:
            self.bad(f"the race's sign says {step['sign']} garage points, the save got {step['points'][1] - step['points'][0]}")
        if (won != step["opened"] or (step["place"] == 1) != won) and to not in had.get("unlocked", {}).get("maps", []):
            self.bad(f"place {step['place']} in {name}, and {to} is {'open' if step['opened'] else 'still locked'}")
        for k in ("records", "garage", "stickers", "endless", "totals"):
            if k == "totals":
                if {x: v for x, v in had[k].items() if x != "pointsEarned"} != {x: v for x, v in has[k].items() if x != "pointsEarned"}:
                    self.bad(f"the race changed the rounds' totals: {had[k]} to {has[k]}")
            elif had.get(k) != has.get(k):
                self.bad(f"the race changed {k} in the save")
        if self.last is not None:
            self.last = {**self.last, "points": has["points"], "maps": self.last["maps"] + ([to] if step["opened"] and to not in self.last["maps"] else []),
                         "races_won": self.last["races_won"] + ([name] if won and name not in self.last["races_won"] else [])}
        step["won"] = won
        return step

    # ---- the whole way
    def play(self):
        self.ready = {r["Name"] for r in csv.DictReader(open(REPO / "data" / "towers.csv", encoding="utf-8-sig")) if r.get("Ready", "True").strip().lower() in ("true", "1", "yes")}
        self.cars_ready = {r["Name"] for r in csv.DictReader(open(REPO / "data" / "car_extras.csv", encoding="utf-8-sig")) if r.get("Ready", "").strip().lower() == "true"}
        reached = []
        for i, where in enumerate([] if self.start else ORDER):
            won = False
            for n in range(self.tries):
                # Once, in the middle of the trip, the game is closed between two waves and the round goes on from its file.
                if where == "Redwater" and n == 0:
                    s = self.round(where, "Easy", close_at=4)
                    at = s["journey"].get("closed_at")
                    s = self.round(where, "Easy", **{"continue": True, "expect_wave": at})
                else:
                    s = self.round(where, "Easy")
                if not s["journey"].get("open", False):
                    break
                won = any(p["won"] and not p["short"] for p in s["journey"].get("paid", []))
                if won:
                    break
            if not won:
                self.bad(f"{where} wasn't won on Easy in {self.tries} tries, so the trip ends here")
                break
            reached.append(where)
            if i + 1 == len(ORDER):
                break
            nxt, through = ORDER[i + 1], False
            for n in range(self.tries * 4):
                s = self.race(nxt, "good" if self.who == "good" or n >= self.tries * 2 else "average")
                through = bool(s.get("opened"))
                if through:
                    break
            if not through:
                self.bad(f"the race to {nxt} wasn't won in {self.tries * 4} tries, so the trip ends here")
                break
        self.reached = reached
        self.stars = {}
        if len(reached) == len(ORDER) or self.start:
            # The way goes on after the last map: the other stars, which open the last towers and tower spots.
            if not self.start:
                self.round("Coast", "Easy", endless=True, last_wave=35)
            for where in [m for m in ORDER if m not in self.skip]:
                for n in range(self.medium):
                    s = self.round(where, "Medium")
                    if s["result"] == "won":
                        break
                self.stars[where] = n + 1 if s["result"] == "won" else None
            if self.last:
                self.owed(self.last, at_end=True)
        return self

    def report(self):
        last = self.last or {}
        # The longest stretch without anything new: no map, race, tower, tower spot, car or sticker, and no first win.
        quiet, most, at, clock, since = [], 0, None, 0.0, 0.0
        rounds = races = lost = raced_lost = 0
        for s in self.steps:
            clock += s.get("seconds", 0)
            rounds += s["kind"] == "round" and not s.get("close_at")
            races += s["kind"] == "race"
            raced_lost += s["kind"] == "race" and not s.get("won")
            lost += s["kind"] == "round" and not s.get("close_at") and s["result"] != "won"
            if s.get("new"):
                quiet, since = [], clock
            else:
                quiet.append(s["no"])
                if clock - since > most:
                    most, at = clock - since, (quiet[0], quiet[-1])
        prices = sorted(int(r["UnlockCost"]) for r in csv.DictReader(open(REPO / "data" / "cars.csv", encoding="utf-8-sig")) if int(r["UnlockCost"]) > 0 and r["Name"] in self.cars_ready)
        first_car = next((s["no"] for s in self.steps if (s.get("earned") or 0) >= prices[0]), None) if prices else None
        earned = max([s.get("earned") or 0 for s in self.steps] or [0])
        self.summary = {"player": self.who, "shop": self.shop, "first_hour": self.first_hour, "reached": len(self.reached), "rounds": rounds, "rounds_lost": lost, "races": races, "races_lost": raced_lost, "hours": round(clock / 3600, 2),
                        "quiet_minutes": round(most / 60), "quiet_steps": at, "earned": earned, "per_hour": round(earned / max(clock / 3600, 0.01)), "first_car_price": prices[0] if prices else None, "first_car_step": first_car, "all_cars": sum(prices), "cars": len(prices)}
        lines = [f"One save from zero, {'with the gentler first hour' if self.first_hour else 'without the gentler first hour'}{', as the tables are' if self.first_hour == self.ships else ', against the tables'}", "",
                 f"Maps reached and won on Easy: {', '.join(self.reached) or 'none'} ({len(self.reached)} of {len(ORDER)})",
                 f"At the end: {last.get('points')} garage points, {last.get('stars')} stars, {last.get('rounds')} rounds, {last.get('spots')} tower spots, {len(last.get('towers', []))} towers, garage {last.get('garage')}",
                 f"Player: {self.who}, spends on {self.shop}. {rounds} rounds ({lost} lost) and {races} races ({raced_lost} lost) in {clock / 3600:.1f} hours of play",
                 f"Longest stretch with nothing new: {most / 60:.0f} minutes, steps {at}",
                 f"Earned {earned} garage points, {self.summary['per_hour']} an hour. The cheapest car costs {prices[0] if prices else '-'} and was in reach at step {first_car}. All {len(prices)} cars cost {sum(prices)}",
                 "Tries until the star on Medium (- is not won in " + str(self.medium) + "): " + ", ".join(f"{m} {t or '-'}" for m, t in self.stars.items()),
                 f"Steps: {len(self.steps)}, in {sum(s['took'] for s in self.steps)} s", "", f"Wrong: {len(self.wrong)}"] + ["  " + w for w in self.wrong] + ["", "Worth knowing:"] + ["  " + n for n in self.notes]
        text = "\n".join(lines) + "\n"
        (self.out / "report.txt").write_text(text, encoding="utf-8")
        (self.out / "steps.json").write_text(json.dumps({"summary": self.summary, "medium_tries": self.stars, "first_hour": self.first_hour, "reached": self.reached, "wrong": self.wrong, "steps": self.steps}, indent=1), encoding="utf-8")
        return text


def main():
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("--first-hour", dest="first_hour", action="store_true", default=None, help="with FirstHour switched on, whatever data/rules.csv says")
    a.add_argument("--no-first-hour", dest="first_hour", action="store_false", help="with FirstHour switched off, whatever data/rules.csv says")
    a.add_argument("--out", default=None, help="where the save and the steps go")
    a.add_argument("--player", default="average", choices=["average", "average-four", "good"], help="average: the average robot in rounds and races, with every tower there is room for. average-four: the big count's average player, who picks four towers by chance. good: the big count's good setup in rounds, which chooses four towers, and the good driver in races")
    a.add_argument("--shop", default="upgrades", choices=["upgrades", "cars", "nothing"], help="what the garage points go to before every round: the cheapest upgrade, the cheapest car, or nothing")
    a.add_argument("--from", dest="start", default=None, help="a folder with a Profile.json: the trip starts from a copy of that save and plays only what comes after the last map, every map on Medium")
    a.add_argument("--skip", default="", help="maps to leave out after the last map, with commas")
    a.add_argument("--medium", type=int, default=1, help="how often each map is tried on Medium until it's won")
    a.add_argument("--seed", type=int, default=0, help="another number gives other rounds")
    a.add_argument("--tries", type=int, default=3, help="how often a map is tried before the trip gives up. A race is tried four times as often")
    args = a.parse_args()
    harness.build(quiet=True)
    missing = [m for m in ORDER + list(RACE_TO.values()) if not (harness.maps() / f"{m}.bin").exists()]
    if missing:
        sys.exit(f"The solid ground of {', '.join(missing)} is missing in {harness.maps()}. Export it with sim/drive/export_world.py, see docs/harness.md")
    trip = Trip(args.out or harness.RUNS / ("journey" if args.first_hour is None else "journey-first-hour" if args.first_hour else "journey-no-first-hour"), args.first_hour, args.tries, args.player, args.shop, args.start, args.medium, args.seed)
    trip.skip = [m for m in args.skip.split(",") if m]
    trip.play()
    print()
    print(trip.report())
    sys.exit(1 if trip.wrong else 0)


if __name__ == "__main__":
    main()
