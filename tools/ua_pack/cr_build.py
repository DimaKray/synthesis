"""Craftoria: збирає ресурспак Craftoria_UA (uk_ua для всього, що моди не перекладають самі).
Вхід: crwork/todo.json, reuse.json, ids.json (cr_extract.py) і переклади crwork/t_*.txt «id\\tукр».
Вихід: <Craftoria>/resourcepacks/Craftoria_UA + вмикає його в options.txt профілю.
Запуск: python tools/ua_pack/cr_build.py"""
import glob
import json
import os
import re
import shutil

from crnorm import norm

PROF = "C:/Users/dimak/curseforge/minecraft/Instances/Craftoria"
PACK = PROF + "/resourcepacks/Craftoria_UA"
HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, 'crwork')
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


def same_ph(a, b):
    return sorted(m.group(0) for m in PH.finditer(a)) == sorted(m.group(0) for m in PH.finditer(b))


todo = json.load(open(os.path.join(W, 'todo.json'), encoding='utf-8'))
tr = dict(json.load(open(os.path.join(W, 'reuse.json'), encoding='utf-8')))
exact = json.load(open(os.path.join(W, 'exact.json'), encoding='utf-8'))  # той самий ключ того самого мода в іншій збірці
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
        ex = exact.get(ns, {}).get(k)
        if ex and same_ph(en, ex):
            out.setdefault(ns, {})[k] = ex
            have += 1
        elif en in tr and same_ph(en, tr[en]):
            out.setdefault(ns, {})[k] = tr[en]
            have += 1
# ручні правки назв, важливіші за все інше: override.tsv «мод\tангл\tукр»
ov = {}
if os.path.exists(os.path.join(W, 'override.tsv')):
    for l in open(os.path.join(W, 'override.tsv'), encoding='utf-8'):
        if l.count('\t') == 2:
            a, b, c = l.rstrip('\r\n').split('\t')
            ov[a, b] = c
for ns, d in out.items():
    for k in d:
        d[k] = norm(todo[ns][k], ov.get((ns, todo[ns][k]), ov.get(('*', todo[ns][k]), d[k])))
if os.path.isdir(PACK):
    shutil.rmtree(PACK)
os.makedirs(PACK)
json.dump({'pack': {'pack_format': 34, 'supported_formats': [34, 48],
                    'description': '§6Craftoria UA§r — український переклад модів'}},
          open(PACK + '/pack.mcmeta', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
for ns, d in out.items():
    p = f'{PACK}/assets/{ns}/lang'
    os.makedirs(p, exist_ok=True)
    json.dump(d, open(p + '/uk_ua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)

# увімкнути пак (і в configureddefaults, щоб новий профіль теж мав)
for opt in (PROF + '/options.txt', PROF + '/configureddefaults/options.txt'):
    if not os.path.exists(opt):
        continue
    lines = open(opt, encoding='utf-8').read().splitlines()
    for i, l in enumerate(lines):
        if l.startswith('resourcePacks:'):
            packs = json.loads(l.split(':', 1)[1])
            if 'file/Craftoria_UA' not in packs:
                packs.append('file/Craftoria_UA')
            lines[i] = 'resourcePacks:' + json.dumps(packs)
    open(opt, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print(f'перекладено ключів: {have} з {total} ({have * 100 // max(total, 1)}%) | проблем: {bad}')
