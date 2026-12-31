#!/usr/bin/env python3
"""Writes what Unreal's own tools would: a header for every engine include the game asks for, the generated headers, and one file that knows every class of the game."""
import glob, os, re, sys

SRC, OUT = sys.argv[1:3]
INC = OUT + '/inc'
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

headers = [f for f in FILES if f.endswith('.h')]

# First pass: collect USTRUCTs with GENERATED_BODY and their reflected fields (e.g. FBuggySurface).
structs = {}
for h in headers:
    text = open(h, encoding='utf-8').read()
    if 'GENERATED_BODY' not in text:
        continue
    now, prop = None, False
    for line in text.split('\n'):
        m = re.match(r'\s*(class|struct)\s+(?:\w+_API\s+)?(\w+)(?:\s+final)?\s*(?::\s*(?:public\s+)?([\w:]+))?[^;]*$', line)
        if m:
            now = m.groups()
        if 'GENERATED_BODY' in line and now:
            if now[0] == 'struct':
                structs[now[1]] = []
            else:
                now = None
        elif now and now[0] == 'struct' and now[1] in structs:
            if 'UPROPERTY' in line:
                prop = True
            clean = re.sub(r'//.*', '', line)
            if prop and ':' not in re.sub(r'UPROPERTY\([^)]*(\([^)]*\))?[^)]*\)', '', clean):
                m = re.search(r'(?:^|\)|\s)(float|int32|bool)\s+(\w+(?:\s*=\s*[^,;]+)?(?:\s*,\s*\w+(?:\s*=\s*[^,;]+)?)*)\s*;', clean)
                if m:
                    kind = {'float': 'f', 'int32': 'i', 'bool': 'b'}[m.group(1)]
                    for p in m.group(2).split(','):
                        structs[now[1]].append((re.match(r'\w+', p.strip()).group(0), kind))
            if prop and ';' in re.sub(r'UPROPERTY\([^)]*(\([^)]*\))?[^)]*\)', '', clean):
                prop = False
structs = {k: v for k, v in structs.items() if v}
struct_pat = '|'.join(re.escape(k) for k in structs)
prop_re = re.compile(r'(?:^|\)|\s)(float|int32|bool' + (('|' + struct_pat) if struct_pat else '') + r')\s+(\w+(?:\s*=\s*[^,;]+)?(?:\s*,\s*\w+(?:\s*=\s*[^,;]+)?)*)\s*;')

classes, holders = [], []
for h in headers:
    text = open(h, encoding='utf-8').read()
    name = os.path.basename(h)[:-2]
    if 'GENERATED_BODY' not in text:
        continue
    holders.append(name)
    tag = f'FID_{name}_h_'
    out = ['#pragma once', '#undef CURRENT_FILE_ID', f'#define CURRENT_FILE_ID {tag}']
    now, prop, pending_cfg = None, False, ''
    for i, line in enumerate(text.split('\n'), 1):
        cm = re.search(r'UCLASS\s*\(([^)]*)\)', line)
        if cm:
            cfg = re.search(r'\bConfig\s*=\s*(\w+)', cm.group(1))
            pending_cfg = cfg.group(1) if cfg else ''
        m = re.match(r'\s*(class|struct)\s+(?:\w+_API\s+)?(\w+)(?:\s+final)?\s*(?::\s*(?:public\s+)?([\w:]+))?[^;]*$', line)
        if m:
            now = m.groups()
        if 'GENERATED_BODY' in line:
            kind, cls, base = now
            if kind == 'class':
                classes.append((cls, base, pending_cfg, []))
                pending_cfg = ''
                out.append(f'#define {tag}{i}_GENERATED_BODY public: typedef {base} Super; typedef {cls} ThisClass; static UClass* StaticClass(); friend struct FMakeObject_; friend struct FGameClasses_; private:')
            else:
                out.append(f'#define {tag}{i}_GENERATED_BODY' + (f' typedef {base} Super;' if base else ''))
                now = None
        elif now and now[0] == 'class' and classes and classes[-1][0] == now[1]:
            if 'UPROPERTY' in line:
                prop = True
            clean = re.sub(r'//.*', '', line)
            if prop and ':' not in re.sub(r'UPROPERTY\([^)]*(\([^)]*\))?[^)]*\)', '', clean):
                m = prop_re.search(clean)
                if m:
                    tname = m.group(1)
                    kind = {'float': 'f', 'int32': 'i', 'bool': 'b'}.get(tname, tname)
                    for p in m.group(2).split(','):
                        classes[-1][3].append((re.match(r'\w+', p.strip()).group(0), kind))
            if prop and ';' in re.sub(r'UPROPERTY\([^)]*(\([^)]*\))?[^)]*\)', '', clean):
                prop = False
    put(f'{INC}/{name}.generated.h', '\n'.join(out) + '\n')


def emit_props(cls, ps):
    out = []
    for pname, kind in ps:
        if kind in ('f', 'i', 'b'):
            out.append(f'Add("{pname}", \'{kind}\', __builtin_offsetof({cls}, {pname}));')
        else:
            fields = ' '.join(f'AddField(S, "{fn}", \'{fk}\', __builtin_offsetof({kind}, {fn}));' for fn, fk in structs[kind])
            out.append(f'{{ FProperty* S = Add("{pname}", \'u\', __builtin_offsetof({cls}, {pname})); {fields} }}')
    return ' '.join(out)


put(f'{OUT}/GameClasses.cpp', '// Written by generate.py.\n#include "WipeoutBuggyPCH.h"\n' + ''.join(f'#include "{n}.h"\n' for n in holders) + '''
struct FGameClasses_
{
	template <class T> static UObject* Make() { return new T(); }
	template <class T> static UClass* Of(const char* Name, UClass* Super, const char* ConfigIni = "") { if constexpr (std::is_abstract_v<T>) return NewClass_(Name, Super, nullptr, ConfigIni); else return NewClass_(Name, Super, &Make<T>, ConfigIni); }
	static void Fill(UClass* C)
	{
		const auto MakeProp = [](const char* Name, int Kind, size_t At) -> FProperty* { FProperty* P = Kind == 'f' ? static_cast<FProperty*>(new FFloatProperty()) : new FProperty(); P->Name_ = FString(Name); P->Kind_ = Kind; P->At_ = At; return P; };
		const auto Add = [C, &MakeProp](const char* Name, int Kind, size_t At) -> FProperty* { FProperty* P = MakeProp(Name, Kind, At); C->Props.push_back(P); return P; };
		const auto AddField = [&MakeProp](FProperty* S, const char* Name, int Kind, size_t At) { S->Fields_.push_back(MakeProp(Name, Kind, At)); };
''' + ''.join(f'\t\tif (C->CppName == "{c}") {{ {emit_props(c, ps)} }}\n' for c, _, _, ps in classes if ps) + '''	}
};
void FillProps_(UClass* C) { FGameClasses_::Fill(C); }
''' + ''.join(f'UClass* {c}::StaticClass() {{ static UClass* K = FGameClasses_::Of<{c}>("{c}", Super::StaticClass(), "{cfg}"); return K; }}\n' for c, _, cfg, _ in classes) + 'void AllGameClasses() { ' + ' '.join(f'{c}::StaticClass();' for c, _, _, _ in classes) + ' }\n')
print(len(wanted), 'engine includes,', len(classes), 'classes,', sum(len(p) for _, _, _, p in classes), 'properties')
