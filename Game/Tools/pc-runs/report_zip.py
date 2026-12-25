"""report_zip.py <folder> <how many: 1 or 1+> <crash|no-crash|any>: checks the problem zips in a folder.

Each has to open, hold its list, the problem, the picture and the computer's facts, and no text in it may hold the Windows user's name,
the computer's name or a folder path. With "crash" one of them needs crash-1.txt. Exit code 1 when something is wrong.
Says which file a find was in, and never repeats the name it found.
"""
import glob, os, re, sys, zipfile

folder, count, crash = sys.argv[1], sys.argv[2], sys.argv[3]
names = [n for n in (os.environ.get('USERNAME', ''), os.environ.get('COMPUTERNAME', '')) if len(n) >= 3]
PATH = re.compile(r'[A-Za-z]:[\\/][A-Za-z0-9_ .-]+[\\/]|[\\/]Users[\\/][^\\/\s"]+|%3A%5C', re.I)
zips = sorted(glob.glob(os.path.join(folder, '*.zip')))
bad = 0
print(f"   {len(zips)} zip" + ('' if len(zips) == 1 else 's') + ': ' + ', '.join(f'{os.path.getsize(z) // 1024} KB' for z in zips))
if (count == '1' and len(zips) != 1) or not zips:
    print(f"   EXPECTED {'one zip' if count == '1' else 'at least one zip'}")
    bad = 1
with_crash = 0
for z in zips:
    try:
        with zipfile.ZipFile(z) as f:
            broken = f.testzip()
            inside = f.namelist()
            if broken:
                print(f"   BROKEN in the zip: {broken}")
                bad = 1
            missing = [n for n in ('what-is-in-here.txt', 'problem.json', 'picture.png', 'computer.txt') if n not in inside]
            if missing:
                print('   MISSING in the zip: ' + ', '.join(missing))
                bad = 1
            with_crash += 'crash-1.txt' in inside
            print('   in it: ' + ', '.join(inside))
            for n in inside:
                if n.lower().endswith('.png'):
                    continue
                text = f.read(n).decode('utf-8', 'replace')
                for who, word in zip(("the user's name", "the computer's name"), names):
                    if re.search(r'(?<![A-Za-z0-9])' + re.escape(word) + r'(?![A-Za-z0-9])', text, re.I):
                        print(f"   {who.upper()} IS IN {n}")
                        bad = 1
                found = PATH.findall(text)
                if found:
                    print(f"   {len(found)} FOLDER PATHS IN {n}")
                    bad = 1
    except zipfile.BadZipFile:
        print("   A ZIP DOESN'T OPEN")
        bad = 1
if crash == 'crash' and not with_crash:
    print('   NO crash-1.txt in the zip after the crash')
    bad = 1
if crash == 'no-crash' and with_crash:
    print('   crash-1.txt is in a zip before anything crashed')
    bad = 1
if not bad:
    print('   every zip opens, has its parts, and no name or folder path in its texts')
sys.exit(bad)
