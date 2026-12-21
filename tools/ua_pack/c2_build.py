"""Continuum 2: збирає ресурспак Continuum_UA (uk_ua для всього, що моди не перекладають самі).
Вхід: c2work/todo.json, reuse.json, ids.json (c2_extract.py) і переклади c2work/t_*.txt «id\\tукр».
Вихід: <Continuum 2>/resourcepacks/Continuum_UA + вмикає його в options.txt профілю.
Запуск: python tools/ua_pack/c2_build.py"""
import glob
import json
import os
import re
import shutil

CONT = "C:/Users/dimak/curseforge/minecraft/Instances/Continuum 2"
PACK = CONT + "/resourcepacks/Continuum_UA"
HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, 'c2work')
PH = re.compile(r'%(\d+\$)?[sdf]|%%|§.|\{\d+\}|\$\([^)]*\)')


def dec(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == '\\' and i + 1 < len(s):
            out.append({'n': '\n', 't': '\t', '\\': '\\'}.get(s[i + 1], '\\' + s[i + 1]))
            i += 2
        else:
            out.append(s[i])
            i += 1
    return ''.join(out)


todo = json.load(open(os.path.join(W, 'todo.json'), encoding='utf-8'))
tr = dict(json.load(open(os.path.join(W, 'reuse.json'), encoding='utf-8')))
ids = json.load(open(os.path.join(W, 'ids.json'), encoding='utf-8'))
by_id = {v: k for k, v in ids.items()}
bad = 0
for f in sorted(glob.glob(os.path.join(W, 't_*.txt'))):
    for n, line in enumerate(open(f, encoding='utf-8'), 1):
        line = line.rstrip('\r\n')
        if not line.strip():
            continue
        try:
            i, text = line.split('\t', 1)
            en = by_id[int(i)]
        except Exception:
            print('погаий рядок', os.path.basename(f), n, line[:60])
            bad += 1
            continue
        text = dec(text)
        if sorted(m.group(0) for m in PH.finditer(en)) != sorted(m.group(0) for m in PH.finditer(text)):
            print('розмітка не збігається', os.path.basename(f), i, repr(en[:60]), '->', repr(text[:60]))
            bad += 1
            continue
        tr[en] = text

out, total, have = {}, 0, 0
for ns, d in todo.items():
    for k, en in d.items():
        total += 1
        if en in tr:
            out.setdefault(ns, {})[k] = tr[en]
            have += 1
if os.path.isdir(PACK):
    shutil.rmtree(PACK)
os.makedirs(PACK)
json.dump({'pack': {'pack_format': 34, 'supported_formats': [34, 48],
                    'description': '§6Continuum UA§r — український переклад модів'}},
          open(PACK + '/pack.mcmeta', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
for ns, d in out.items():
    p = f'{PACK}/assets/{ns}/lang'
    os.makedirs(p, exist_ok=True)
    json.dump(d, open(p + '/uk_ua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)

# увімкнути пак (і в configureddefaults, щоб новий профіль теж мав)
for opt in (CONT + '/options.txt', CONT + '/configureddefaults/options.txt'):
    if not os.path.exists(opt):
        continue
    lines = open(opt, encoding='utf-8').read().splitlines()
    for i, l in enumerate(lines):
        if l.startswith('resourcePacks:'):
            packs = json.loads(l.split(':', 1)[1])
            if 'file/Continuum_UA' not in packs:
                packs.append('file/Continuum_UA')
            lines[i] = 'resourcePacks:' + json.dumps(packs)
    open(opt, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print(f'перекладено ключів: {have} з {total} ({have * 100 // max(total, 1)}%) | проблем: {bad}')
