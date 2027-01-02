#!/usr/bin/env python3
"""Finds local names that hide a name from outside, which Windows refuses (C4458, C4459) and clang lets pass:
a member that a class has from its base, Unreal's own actor included, and a setting that came in with "using namespace".

    python3 harness/names.py [Game/Source/WipeoutBuggy]     prints every one, and ends with 1 if there are any
"""
import glob, os, re, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Game', 'Source', 'WipeoutBuggy')
ENGINE = {
    'AActor': 'Owner Instigator Children Tags Layers RootComponent InputComponent InputPriority CreationTime PivotOffset PrimaryActorTick NetDriverName BlueprintCreatedComponents InstanceComponents AttachmentReplication ReplicatedMovement',
    'APawn': 'Controller PlayerState BaseEyeHeight AutoPossessPlayer AutoPossessAI LastHitBy',
    'AController': 'PlayerState Pawn Character ControlRotation StateName TransformComponent StartSpot',
    'APlayerController': 'Player AcknowledgedPawn MyHUD PlayerCameraManager PlayerInput CheatManager ClickEventKeys NetConnection HiddenActors',
    'AHUD': 'PlayerOwner Canvas DebugCanvas HitBoxMap DebugDisplay',
    'UActorComponent': 'PrimaryComponentTick ComponentTags AssetUserData UCSSerializationIndex',
    'USceneComponent': 'PrimaryComponentTick ComponentTags ComponentVelocity Mobility DetailMode Bounds',
    'SWidget': 'Clipping PersistentState',
}
UP = {'APawn': 'AActor', 'AController': 'AActor', 'APlayerController': 'AController', 'AHUD': 'AActor', 'AGameModeBase': 'AActor', 'AInfo': 'AActor'}
TYPE = r'(?:const\s+)?(?:static\s+)?(?:const\s+)?(?:auto|float|double|bool|int|u?int\d+|[FTEAUS][A-Z]\w*(?:::\w+)*(?:<[^;={}]*>)?)\s*(?:const\s*)?[&*]{0,2}\s*'
LOCAL = re.compile(r'(?:^|[;{(,]|\bfor\s*\(|\bif\s*\()\s*' + TYPE + r'\b([A-Za-z]\w*)\s*(?==[^=]|;|\{|\(|\[|,|\)|:[^:])')
clean = lambda s: re.sub(r'"(?:\\.|[^"\\\n])*"', '""', re.sub(r'//[^\n]*', '', re.sub(r'/\*.*?\*/', lambda m: '\n' * m.group().count('\n'), s, flags=re.S)))


def close(s, i):
    """The place after the brace that closes the one at i."""
    d = 0
    for j in range(i, len(s)):
        d += (s[j] == '{') - (s[j] == '}')
        if not d: return j + 1
    return len(s)


def flat(s):
    """Only what stands at the top of a body."""
    out, i = '', 0
    while i < len(s):
        if s[i] == '{': i = close(s, i); out += ';'
        else: out += s[i]; i += 1
    return out


files = {f: clean(open(f, encoding='utf-8', errors='replace').read()) for f in sorted(glob.glob(os.path.join(ROOT, '*.h')) + glob.glob(os.path.join(ROOT, '*.cpp')))}
fields, base, spaces = {k: set(v.split()) for k, v in ENGINE.items()}, dict(UP), {}
for name, text in files.items():
    for m in re.finditer(r'\b(?:class|struct)\s+(?:alignas\(\d+\)\s*)?(\w+)(?:\s+final)?\s*(?::\s*(?:public|private)?\s*(\w+)[^{;]*)?\{', text):
        body = flat(text[m.end():close(text, m.end() - 1) - 1])
        if m.group(2): base[m.group(1)] = m.group(2)
        names = fields.setdefault(m.group(1), set())
        for d in body.split(';'):
            d = re.sub(r'^\s*(?:public|private|protected)\s*:', '', re.sub(r'U(?:PROPERTY|CLASS)\([^)]*\)|GENERATED_BODY\(\)', '', d)).strip()
            if '(' in d.split('=')[0] or re.match(r'(?:using|typedef|friend|enum|static|class|struct|template)\b', d): continue
            first = re.match(TYPE + r'(\w+)', d)
            if first: names.add(first.group(1)); names.update(re.findall(r',\s*[*&]?(\w+)\s*(?==|,|$|\[)', re.sub(r'\([^()]*\)|<[^<>]*>', '', d[first.end():])))
    for m in re.finditer(r'\bnamespace\s+(\w+)\s*\{', text) if name.endswith('.h') else ():
        for d in flat(text[m.end():close(text, m.end() - 1) - 1]).split(';'):
            one = re.match(r'\s*(?:extern|inline|constexpr|static|const|\s)+' + TYPE + r'(\w+)(.*)', d, re.S)
            if one and '(' not in d.split('=')[0]: spaces.setdefault(m.group(1), set()).update([one.group(1)] + re.findall(r',\s*(\w+)\s*(?==|,|$)', one.group(2)))

bad = 0
for f, text in files.items():
    if not f.endswith('.cpp'): continue
    def look(start, end, names, what):
        global bad
        for m in LOCAL.finditer(text, start, end):
            if m.group(1) in names:
                print(f"{os.path.basename(f)}:{text.count(chr(10), 0, m.start(1)) + 1}: {m.group(1)} hides {what}"); bad += 1
    for m in re.finditer(r'^(?:[\w:<>,*&]+[ \t*&]+)*?(\w+)::~?\w+\s*\(', text, re.M):
        open_ = text.find('{', m.end()); stop = text.find(';', m.end())
        if open_ < 0 or 0 <= stop < open_: continue
        names, k = set(), base.get(m.group(1))
        while k: names |= fields.get(k, set()); k = base.get(k)
        if names: look(open_, close(text, open_), names, f"a member {m.group(1)} has from its base")
    for u in re.finditer(r'using namespace (\w+)', text):
        # It counts up to the end of the block it stands in.
        depth, stop = 0, len(text)
        for j in range(u.end(), len(text)):
            depth += (text[j] == '{') - (text[j] == '}')
            if depth < 0: stop = j; break
        for m in re.compile(r'[\)\]]\s*(?:const|override|mutable|\s)*\{').finditer(text, u.end(), stop):
            look(m.end() - 1, close(text, m.end() - 1), spaces.get(u.group(1), set()), f'a name from {u.group(1)}')
sys.exit(1 if bad else 0)
