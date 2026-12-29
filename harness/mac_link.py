"""Links the harness on a Mac, whose linker has no --wrap. The object that defines a wrapped function gets it under the name __real_..., and everybody else's calls go to __wrap_...
mac_link.py <build folder> <result> <compiler> --wrap=<name>... <objects and libraries>"""
import subprocess, sys
from pathlib import Path

out, result, cxx, *rest = sys.argv[1:]
names = [a.split("=", 1)[1] for a in rest if a.startswith("--wrap=")]
files = [a for a in rest if not a.startswith("--wrap=")]
objects = [a for a in files if a.endswith(".o")]
here = Path(out) / "wrapped"
here.mkdir(exist_ok=True)

owns, at = {}, None
for line in subprocess.run(["nm", "-gUA", *objects], capture_output=True, text=True).stdout.splitlines():
    at, _, rest_ = line.partition(": ")
    symbol = rest_.split()[-1] if rest_.split() else ""
    if symbol.startswith("_") and symbol[1:] in names:
        owns.setdefault(at, []).append(symbol[1:])
missing = set(names) - {n for v in owns.values() for n in v}
if missing:
    sys.exit(f"nobody defines {', '.join(sorted(missing))}")
for old, mine in owns.items():
    new = here / Path(old).name
    subprocess.run(["ld", "-r", old, "-o", str(new), *[x for n in mine for x in ("-alias", f"_{n}", f"___real_{n}")]], check=True)
    hide = new.with_suffix(".txt")
    hide.write_text("".join(f"_{n}\n" for n in mine))
    subprocess.run(["nmedit", "-R", str(hide), str(new)], check=True)
    files[files.index(old)] = str(new)
sys.exit(subprocess.run([cxx, *files, *[f"-Wl,-alias,___wrap_{n},_{n}" for n in names], "-Wl,-U,___llvm_profile_write_file", "-o", result]).returncode)
