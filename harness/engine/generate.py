#!/usr/bin/env python3
"""Writes what Unreal's own tools would: a header for every engine include the game asks for, the generated headers, and one file that knows every class of the game."""
import glob, os, re, sys

SRC, OUT = sys.argv[1:3]
STAMP = sys.argv[3] if len(sys.argv) > 3 else None
INC = OUT + '/inc'

if STAMP and os.path.exists(STAMP) and os.path.exists(f'{OUT}/GameClasses.cpp'):
    stamp_m = os.stat(STAMP).st_mtime
    newest = os.stat(__file__).st_mtime
    with os.scandir(SRC) as it:
        for e in it:
            if e.name.endswith(('.h', '.cpp', '.inl')):
                m = e.stat().st_mtime
                if m > newest:
                    newest = m
    if newest <= stamp_m:
        sys.exit(0)

FILES = sorted(glob.glob(SRC + '/*.h') + glob.glob(SRC + '/*.cpp') + glob.glob(SRC + '/*.inl'))
OWN = {os.path.basename(f) for f in FILES}


def put(path, text):
    """Only touches files that change, so that the next build has less to do."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path) or open(path, encoding='utf-8').read() != text:
        open(path, 'w', encoding='utf-8').write(text)


wanted = set()
for f in FILES:
    text = open(f, encoding='utf-8').read()
    # What a file asks for with __has_include may be missing. An empty one would look like the real one.
    maybe = set(re.findall(r'__has_include\s*\(\s*"([^"]+)"', text))
    for name in re.findall(r'^\s*#\s*include\s+"([^"]+)"', text, re.M):
        if name not in OWN | maybe and not name.endswith('.generated.h'):
            wanted.add(name)
for name in wanted:
    put(f'{INC}/{name}', '#pragma once\n#include "Engine.h"\n')

classes, holders = [], []
for h in [f for f in FILES if f.endswith('.h')]:
    text = open(h, encoding='utf-8').read()
    name = os.path.basename(h)[:-2]
    if 'GENERATED_BODY' not in text:
        continue
    holders.append(name)
    tag = f'FID_{name}_h_'
    out = ['#pragma once', '#undef CURRENT_FILE_ID', f'#define CURRENT_FILE_ID {tag}']
    now, prop = None, False
    for i, line in enumerate(text.split('\n'), 1):
        m = re.match(r'\s*(class|struct)\s+(?:\w+_API\s+)?(\w+)(?:\s+final)?\s*(?::\s*(?:public\s+)?([\w:]+))?[^;]*$', line)
        if m:
            now = m.groups()
        if 'GENERATED_BODY' in line:
            kind, cls, base = now
            if kind == 'class':
                classes.append((cls, base, []))
                out.append(f'#define {tag}{i}_GENERATED_BODY public: typedef {base} Super; typedef {cls} ThisClass; static UClass* StaticClass(); friend struct FMakeObject_; friend struct FGameClasses_; private:')
            else:
                out.append(f'#define {tag}{i}_GENERATED_BODY' + (f' typedef {base} Super;' if base else ''))
                now = None
        elif now and now[0] == 'class' and classes and classes[-1][0] == now[1]:
            if 'UPROPERTY' in line:
                prop = True
            m = re.search(r'(?:^|\)|\s)float\s+(\w+(?:\s*=\s*[^,;]+)?(?:\s*,\s*\w+(?:\s*=\s*[^,;]+)?)*)\s*;', re.sub(r'//.*', '', line)) if prop else None
            if m:
                classes[-1][2].extend(re.match(r'\w+', p.strip()).group(0) for p in m.group(1).split(','))
            if prop and ';' in re.sub(r'UPROPERTY\([^)]*(\([^)]*\))?[^)]*\)', '', line):
                prop = False
    put(f'{INC}/{name}.generated.h', '\n'.join(out) + '\n')

put(f'{OUT}/GameClasses.cpp', '// Written by generate.py.\n#include "WipeoutBuggyPCH.h"\n' + ''.join(f'#include "{n}.h"\n' for n in holders) + '''
struct FGameClasses_
{
	template <class T> static UObject* Make() { return new T(); }
	template <class T> static UClass* Of(const char* Name, UClass* Super) { if constexpr (std::is_abstract_v<T>) return NewClass_(Name, Super, nullptr); else return NewClass_(Name, Super, &Make<T>); }
	static void Fill(UClass* C)
	{
		const auto Add = [C](const char* Name, size_t At) { auto* P = new FFloatProperty(); P->Name_ = FString(Name); P->Kind_ = 'f'; P->At_ = At; C->Props.push_back(P); };
''' + ''.join(f'\t\tif (C->CppName == "{c}") {{ ' + ' '.join(f'Add("{p}", __builtin_offsetof({c}, {p}));' for p in ps) + ' }\n' for c, _, ps in classes if ps) + '''	}
};
void FillProps_(UClass* C) { FGameClasses_::Fill(C); }
''' + ''.join(f'UClass* {c}::StaticClass() {{ static UClass* K = FGameClasses_::Of<{c}>("{c}", Super::StaticClass()); return K; }}\n' for c, _, _ in classes) + 'void AllGameClasses() { ' + ' '.join(f'{c}::StaticClass();' for c, _, _ in classes) + ' }\n')
print(len(wanted), 'engine includes,', len(classes), 'classes,', sum(len(p) for _, _, p in classes), 'numbers')
if STAMP:
    os.makedirs(os.path.dirname(STAMP) or '.', exist_ok=True)
    open(STAMP, 'w').close()
