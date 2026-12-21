"""Continuum 2: збирає всі рядки модів без українського перекладу.
Вихід (tools/ua_pack/c2work/):
  todo.json  — {ns: {key: en}} усе, чого немає в uk_ua мода;
  reuse.json — {en: uk} готові переклади (з uk_ua інших модів Continuum і Capitalism + пак Capitalism_UA);
  ids.json   — стабільні номери рядків {en: id} (у git);
  b_NNN.txt  — порції неперекладених рядків «id\\ttext» (\\n як \\\\n), від важливих до декоративних.
Переклад кладемо в c2work/t_NNN.txt «id\\tукр»; збирає пак c2_build.py.
Запуск: python tools/ua_pack/c2_extract.py"""
import collections
import glob
import json
import os
import re
import zipfile

CONT = "C:/Users/dimak/curseforge/minecraft/Instances/Continuum 2"
CAP = "C:/Users/dimak/curseforge/minecraft/Instances/Capitalism"
HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, 'c2work')
os.makedirs(W, exist_ok=True)
DECOR = {'chipped', 'chisel', 'betterblockz', 'ferdinandsflowers', 'rechiseled', 'vanillabackport', 'nep'}
NAME = re.compile(r'^(item|block|entity|fluid|fluid_type|effect|enchantment|biome|itemGroup|attribute|painting|trim_material|trim_pattern|jukebox_song)\.')
BATCH_CHARS = 9000


def scan(root):
    out = {}
    for j in glob.glob(root + '/mods/*.jar'):
        try:
            z = zipfile.ZipFile(j)
        except Exception:
            continue
        for n in z.namelist():
            m = re.match(r'assets/([^/]+)/lang/(en_us|uk_ua)\.json$', n)
            if m:
                try:
                    d = json.loads(z.read(n).decode('utf-8-sig'))
                except Exception:
                    continue
                if isinstance(d, dict):
                    out.setdefault(m.group(1), {}).setdefault(m.group(2), {}).update(d)
    return out


def esc(s):
    return s.replace('\\', '\\\\').replace('\n', '\\n').replace('\t', '\\t').replace('\r', '')


cont, cap = scan(CONT), scan(CAP)
for f in glob.glob(CAP + '/resourcepacks/Capitalism_UA/assets/*/lang/uk_ua.json'):
    ns = f.replace('\\', '/').split('/')[-3]
    cap.setdefault(ns, {}).setdefault('uk_ua', {}).update(json.load(open(f, encoding='utf-8')))

votes = collections.defaultdict(collections.Counter)
for src in (cont, cap):
    for ns, L in src.items():
        en, uk = L.get('en_us', {}), L.get('uk_ua', {})
        for k, v in uk.items():
            if isinstance(v, str) and v.strip() and isinstance(en.get(k), str) and en[k] != v:
                votes[en[k]][v] += 1
reuse = {e: c.most_common(1)[0][0] for e, c in votes.items()}

todo, prio = {}, {}
for ns, L in cont.items():
    en, uk = L.get('en_us', {}), L.get('uk_ua', {})
    for k, v in en.items():
        if not isinstance(v, str) or not re.search('[A-Za-z]', v) or re.fullmatch(r'[IVXLCDM]+', v.strip()):
            continue
        if isinstance(uk.get(k), str) and uk[k].strip():
            continue
        todo.setdefault(ns, {})[k] = v
        if ns in DECOR:
            p = 3
        elif NAME.match(k) and len(v) <= 80 and not re.search(r'\.(desc|tooltip|lore|info)', k):
            p = 0
        elif len(v) <= 200 and not re.search(r'(config|\.option|\.comment)', k):
            p = 1
        else:
            p = 2
        prio[v] = min(prio.get(v, 9), p)

json.dump(todo, open(os.path.join(W, 'todo.json'), 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(reuse, open(os.path.join(W, 'reuse.json'), 'w', encoding='utf-8'), ensure_ascii=False)

ids_path = os.path.join(W, 'ids.json')
ids = json.load(open(ids_path, encoding='utf-8')) if os.path.exists(ids_path) else {}
done = set()
for f in glob.glob(os.path.join(W, 't_*.txt')):
    for line in open(f, encoding='utf-8'):
        if '\t' in line:
            done.add(int(line.split('\t', 1)[0]))
need = sorted((e for e in prio if e not in reuse), key=lambda e: (prio[e], e.lower()))
nxt = max(ids.values(), default=-1) + 1
for e in need:
    if e not in ids:
        ids[e] = nxt
        nxt += 1
json.dump(ids, open(ids_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

for f in glob.glob(os.path.join(W, 'b_*.txt')):
    os.remove(f)
left = [e for e in need if ids[e] not in done]
bn, cur, size = 0, [], 0
for e in left:
    cur.append(f'{ids[e]}\t{esc(e)}')
    size += len(e)
    if size >= BATCH_CHARS:
        open(os.path.join(W, f'b_{bn:03d}.txt'), 'w', encoding='utf-8').write('\n'.join(cur) + '\n')
        bn, cur, size = bn + 1, [], 0
if cur:
    open(os.path.join(W, f'b_{bn:03d}.txt'), 'w', encoding='utf-8').write('\n'.join(cur) + '\n')
    bn += 1
pc = collections.Counter(prio[e] for e in left)
print('ключів без укр.:', sum(len(d) for d in todo.values()), '| готових з інших модів:', sum(1 for d in todo.values() for v in d.values() if v in reuse),
      '| унікальних до перекладу:', len(need), '| ще не перекладено:', len(left), '| порцій:', bn, '| за пріоритетом:', dict(sorted(pc.items())))
