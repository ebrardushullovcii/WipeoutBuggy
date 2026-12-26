"""Tests the zip a friend sends after F3. It writes files full of names and folder paths, lets the game's own code pack them, and looks into the zip with Python."""
import json, os, re, subprocess, tempfile, time, zipfile
from pathlib import Path

OTHER = "Åsa Müller"
PEOPLE = "Users"  # apart from the names behind it, because the check before a commit stops at whole paths like that

# A line as it could be in a log, what a text in the zip says instead, and what game data says instead, if that's something else.
LINES = [
    (rf"Loading C:\{PEOPLE}\Jo Miller\AppData\Local\WipeoutBuggy\Saved\x.json now", "Loading [folder]/x.json now", None),
    (rf'"C:\{PEOPLE}\Jo Miller\Desktop\Wipeout Buggy\WipeoutBuggy.exe" -log', '"[folder]/WipeoutBuggy.exe" -log', None),
    ("D:/Spiele/Größe/WipeoutBuggy/Content/a.pak: not found", "[folder]/a.pak: not found", None),
    (rf"C:\{PEOPLE}\Jo Miller", "[folder]/", None),
    (r"\\NAS-of-Jo\share\games\a.txt", "[folder]/a.txt", None),
    ("../../../WipeoutBuggy/Saved/Logs/b.log", "[folder]/b.log", None),
    (rf"C:\\{PEOPLE}\\Jo Miller\\Documents\\c.txt", "[folder]/c.txt", None),
    (f"file:///C:/{PEOPLE}/Jo%20Miller/d.txt", "file:///[folder]/d.txt", None),
    ("/home/jo/games/e.txt and /tmp/f.txt", None, None),
    ("LogInit: Computer: DESKTOP-4F2K9QX", "LogInit: Computer: [computer]", None),
    ("LogInit: User: jomiller, MAX", "LogInit: User: [name], [name]", "LogInit: User: jomiller, MAX"),
    ("Max speed 40, Maximum 50, a/b, 1:2, 10:30", "[name] speed 40, Maximum 50, a/b, 1:2, 10:30", "Max speed 40, Maximum 50, a/b, 1:2, 10:30"),
    ("/Game/Maps/Desert.Desert loaded", "/Game/Maps/Desert.Desert loaded", None),
    ("It got stuck. Then: nothing... why?", "It got stuck. Then: nothing... why?", None),
    (r"Saved to D:\Saves\JoMiller", "Saved to [folder]/[name]", None),
    ("D:/a/Jo Miller.sav, then E:/b/c.txt", "[folder]/[name].sav, then [folder]/c.txt", None),
    (f"at=C%3A%5C{PEOPLE}%5CJoMiller%5Cx.txt", "at=[folder]/x.txt", None),
    ("100%25 of 5%20x", "100%25 of 5%20x", None),
    (f"https://example.com/{PEOPLE}/list", None, None),
    # Somebody whose Windows name has a space and letters that aren't English.
    (rf"Loading C:\{PEOPLE}\{OTHER}\AppData\Local\WipeoutBuggy\Saved\Logs\WipeoutBuggy.log now", "Loading [folder]/WipeoutBuggy.log now", None),
    (rf'"C:\{PEOPLE}\{OTHER}\Desktop\Wipeout Buggy\WipeoutBuggy.exe" -log', '"[folder]/WipeoutBuggy.exe" -log', None),
    (rf"C:\{PEOPLE}\{OTHER}", "[folder]/", None),
    (f"file:///C:/{PEOPLE}/%C3%85sa%20M%C3%BCller/d.txt", "file:///[folder]/d.txt", None),
    (f"LogInit: User: {OTHER}", "LogInit: User: [name]", f"LogInit: User: {OTHER}"),
    ("Greetings from Müller, and from Müllers", "Greetings from [name], and from Müllers", "Greetings from Müller, and from Müllers"),
    (rf"Saved to D:\Saves\{OTHER}\Round.json", "Saved to [folder]/Round.json", None),
]
SECRET = re.compile(r"jo ?miller|jo%20miller|DESKTOP-4F2K9QX|åsa|müller(?!s)|%C3%85sa|appdata|[a-z]:[\\/]+[a-z]|spiele|/home/|\\\\|MachineId|airpods|private-launch-value|0123456789abcdef", re.I)
PATH = rf"C:\{PEOPLE}\Jo Miller\AppData\Local\WipeoutBuggy"


def fill(at):
    for d in ("problem", "Crashes/UECC-Windows-1", "Crashes/UECC-Windows-Old", "out"):
        (at / d).mkdir(parents=True)
    put = lambda name, text: (at / name).write_text(text, encoding="utf-8")
    put("problem/problem.json", json.dumps({"kind": "annoying", "words": f"Größe stuck, see {PATH}\\x.png", "round": "a.jsonl", "driver": "Max", "map": "/Game/Maps/Desert", "last": [{"x": 1.25, "folder": PATH}]}))
    (at / "problem/picture.png").write_bytes(b"\x89PNG\r\n\x1a\n" + os.urandom(5000))
    put("problem/moment.json", json.dumps({"from": PATH + r"\Saved\Moments\m.json", "wave": 7}))
    put("round.jsonl", "\n".join(json.dumps({"t": i, "event": "tower", "by": "Max", "file": PATH + r"\r.json"}) for i in range(400)) + '\n{"t": 400, "file": "C:\\\\' + PEOPLE + '\\\\Jo Mil')
    put("Settings.json", json.dumps({"Volume": 0.5, "Computer": "DESKTOP-4F2K9QX"}))
    long = "".join(f"LogTemp: {i} opened {PATH}\\Saved\\{i}.json\n" for i in range(20000))
    put("game.log", "LogInit: first line\n" + long + 'LogInit: Command Line: -ReportTo=D:/Reports/private-launch-value\nLogCsvProfiler: Metadata set : loginid="0123456789abcdef"\nLogInit: MachineId=0123456789abcdef\nLogAudioMixer: Display: Using Audio Hardware Device Headphones (Ann\'s AirPods Pro)\n' + rf"LogTemp: kept C:\{PEOPLE}\{OTHER}\AppData\Local\WipeoutBuggy\Saved\Profile.json for {OTHER}" + "\nLogInit: last line for Jo Miller\n")
    put("Crashes/ShippingCrash_1.txt", f"Crash in {PATH}\\Binaries\\WipeoutBuggy.exe\nCommandLine: -ReportTo=D:/Reports/private-launch-value\nMachineId=0123456789abcdef\nWriteCrash: 0x7ff6\n")
    put("Crashes/ShippingCrash_old.txt", "too old")
    os.utime(at / "Crashes/ShippingCrash_old.txt", (time.time() - 30 * 86400,) * 2)
    put("Crashes/UECC-Windows-1/CrashContext.runtime-xml", f"<X><MachineId>0123456789abcdef</MachineId><UserName>JoMiller</UserName><ErrorMessage>No {PATH}\\q.txt</ErrorMessage><CallStack>one\ntwo</CallStack></X>")
    put("Crashes/UECC-Windows-Old/CrashContext.runtime-xml", "<X><CrashType>Ensure</CrashType><ErrorMessage>went on</ErrorMessage></X>")
    (at / "Crashes/UECC-Windows-1/UEMinidump.dmp").write_bytes(b"Jo Miller" * 100)
    put("lines.txt", "\n".join(l[0] for l in LINES))


def test(play):
    wrong = []
    def expect(good, what):
        if not good:
            wrong.append(what)
    with tempfile.TemporaryDirectory() as tmp:
        at = Path(tmp) / PEOPLE / OTHER / "Saved"  # the game's own files lie in such a folder too
        at.mkdir(parents=True)
        fill(at)
        r = subprocess.run([str(play), "problemzip", str(at)])
        if r.returncode:
            return r.returncode
        quick = []
        for report in (at / "Reports").glob("*.zip"):
            with zipfile.ZipFile(report) as z:
                quick.append(json.loads(z.read("problem.json"))["words"])
        expect(sorted(quick) == ["1", "2", "3", "4"], f"quick reports lost or duplicated: {quick}")
        out = sorted(p.name for p in (at / "out").iterdir())
        expect(out == ["All of it.zip", "lines.txt"], f"there are other files than expected: {out}")
        with zipfile.ZipFile(at / "out/All of it.zip") as z:
            expect(z.testzip() is None, "the zip is broken")
            names = z.namelist()
            all_ = {n: z.read(n) for n in names}
        expect(names == ["what-is-in-here.txt", "problem.json", "picture.png", "moment.json", "round.jsonl", "settings.json", "computer.txt", "crash-1.txt", "crash-2.txt", "log.txt"], f"in the zip: {names}")
        for n, b in all_.items():
            if n.endswith(".png"):
                expect(b == (at / "problem/picture.png").read_bytes(), "the picture changed")
                continue
            text = b.decode("utf-8")
            if hit := SECRET.search(text):
                wrong.append(f"{n} still says {text[max(0, hit.start() - 40):hit.end() + 40]!r}")
            if n not in ("what-is-in-here.txt",):
                expect(n in all_["what-is-in-here.txt"].decode(), f"what-is-in-here.txt doesn't mention {n}")
        p = json.loads(all_["problem.json"])
        expect(p["words"] == "Größe stuck, see [folder]/x.png" and p["driver"] == "Max" and p["map"] == "/Game/Maps/Desert" and p["last"][0]["x"] == 1.25, f"problem.json lost something: {p}")
        rows = [json.loads(l) for l in all_["round.jsonl"].decode().splitlines()]
        expect(len(rows) == 400 and rows[3] == {"t": 3, "event": "tower", "by": "Max", "file": "[folder]/r.json"}, "round.jsonl isn't the 400 whole lines")
        log = all_["log.txt"].decode().splitlines()
        expect(log[-1] == "LogInit: last line for [name]" and re.fullmatch(r"LogTemp: \d+ opened \[folder\]/\d+\.json", log[0]) and len(log) > 5000, f"log.txt starts or ends wrong: {log[0]!r}, {log[-1]!r}, {len(log)} lines")
        crashes = all_["crash-1.txt"].decode() + all_["crash-2.txt"].decode()
        expect("WriteCrash: 0x7ff6" in crashes and "one\ntwo" in crashes and "too old" not in crashes and "went on" not in crashes, "the crash files are wrong")
        got = (at / "out/lines.txt").read_text(encoding="utf-8").splitlines()
        expect(len(got) == 2 * len(LINES), "some lines are missing")
        for i, (line, text, data) in enumerate(LINES):
            if text is None:
                print(f"  {line!r} becomes {got[2 * i]!r}")
                continue
            expect(got[2 * i] == text, f"{line!r} became {got[2 * i]!r}")
            expect(got[2 * i + 1] == (data or text), f"in game data {line!r} became {got[2 * i + 1]!r}")
    for w in wrong:
        print("WRONG:", w)
    print(f"The zip after F3: {len(wrong)} things wrong" if wrong else "The zip after F3: all fine, no name and no folder path in it")
    return 1 if wrong else 0
