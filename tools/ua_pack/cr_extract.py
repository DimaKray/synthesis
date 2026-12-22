"""Craftoria: збирає всі рядки модів без українського перекладу (за зразком c2_extract.py).
Вихід (tools/ua_pack/crwork/):
  todo.json  — {ns: {key: en}} усе, чого немає в uk_ua мода;
  reuse.json — {en: uk} готові переклади (uk_ua модів Craftoria, Continuum, Capitalism + паки Continuum_UA і Capitalism_UA);
  ids.json   — стабільні номери рядків {en: id} (у git);
  b_NNN.txt  — порції неперекладених рядків «id\\ttext» (\\n як \\\\n), від важливих до декоративних.
Переклад кладемо в crwork/t_NNN.txt «id\\tукр»; збирає пак cr_build.py.
Запуск: python tools/ua_pack/cr_extract.py"""
import collections
import glob
import io
import json
import os
import re
import zipfile

CRAFT = "C:/Users/dimak/curseforge/minecraft/Instances/Craftoria"
CONT = "C:/Users/dimak/curseforge/minecraft/Instances/Continuum 2"
CAP = "C:/Users/dimak/curseforge/minecraft/Instances/Capitalism"
HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, 'crwork')
os.makedirs(W, exist_ok=True)
DECOR = {'chipped', 'chisel', 'betterblockz', 'ferdinandsflowers', 'rechiseled', 'vanillabackport', 'nep'}
NAME = re.compile(r'^(item|block|entity|fluid|fluid_type|effect|enchantment|biome|itemGroup|attribute|painting|trim_material|trim_pattern|jukebox_song)\.')
BATCH_CHARS = 9000


def load(raw):
    """JSON із поблажками: BOM, переноси в рядках, зайві коми, коментарі."""
    t = raw.decode('utf-8-sig')
    try:
        return json.loads(t, strict=False)
    except ValueError:
        t = re.sub(r'^\s*//.*$', '', t, flags=re.M)
        return json.loads(re.sub(r',(\s*[}\]])', r'\1', t), strict=False)


def scan_jar(z, out, depth=0):
    """Мовні файли jar-а разом із вкладеними бібліотеками (META-INF/jarjar)."""
    for n in z.namelist():
        if depth < 3 and n.startswith('META-INF/jarjar/') and n.endswith('.jar'):
            scan_jar(zipfile.ZipFile(io.BytesIO(z.read(n))), out, depth + 1)
            continue
        m = re.match(r'assets/([^/]+)/lang/(en_us|uk_ua)\.json$', n)
        if m:
            try:
                d = load(z.read(n))
            except Exception as e:
                print('не читається', z.filename, n, e)
                continue
            if isinstance(d, dict):
                out.setdefault(m.group(1), {}).setdefault(m.group(2), {}).update(d)


def scan_fallback(z, out):
    """Тексти з даних мода {"translate": ключ, "fallback": англ}, яких немає в en_us."""
    def walk(o):
        if isinstance(o, dict):
            if isinstance(o.get('translate'), str) and isinstance(o.get('fallback'), str):
                yield o['translate'], o['fallback']
            for v in o.values():
                yield from walk(v)
        elif isinstance(o, list):
            for v in o:
                yield from walk(v)
    for n in z.namelist():
        if n.startswith('data/') and n.endswith('.json') and '/advancement' in n:
            raw = z.read(n)
            if b'"fallback"' in raw:
                try:
                    pairs = list(walk(load(raw)))
                except ValueError:
                    continue
                for k, v in pairs:
                    out.setdefault(n.split('/')[1], {}).setdefault('en_us', {}).setdefault(k, v)


def scan(root):
    out = {}
    for j in glob.glob(root + '/mods/*.jar'):
        try:
            z = zipfile.ZipFile(j)
        except Exception:
            continue
        scan_jar(z, out)
        scan_fallback(z, out)
    for f in glob.glob(root + '/kubejs/assets/*/lang/*.json'):
        p = f.replace('\\', '/').split('/')
        if p[-1] in ('en_us.json', 'uk_ua.json'):
            d = json.loads(open(f, encoding='utf-8-sig').read())
            out.setdefault(p[-3], {}).setdefault(p[-1][:-5], {}).update(d)
    # назви, які збірка задає скриптом KubeJS (ClientEvents.lang('en_us', ...)): перекриваємо в тому ж моді
    js = root + '/kubejs/client_scripts/Lang/en_us.js'
    if os.path.exists(js):
        t = re.sub(r'^\s*//.*$', '', open(js, encoding='utf-8').read(), flags=re.M)
        for m in re.finditer(r"""(['"])([\w./:-]+)\1\s*:\s*(['"`])((?:\\.|(?!\3).)*)\3""", t):
            k, v = m.group(2), re.sub(r'\\(.)', lambda x: {'n': '\n'}.get(x[1], x[1]), m.group(4))
            ns = next((n for n, L in out.items() if k in L.get('en_us', {})), 'craftoria')
            L = out.setdefault(ns, {})
            L.setdefault('en_us', {})[k] = v
            L.get('uk_ua', {}).pop(k, None)
    return out


def fake_uk(en, uk):
    """«Український» рядок мода, що насправді лишився англійським."""
    return re.search('[A-Za-z]{3}', re.sub(r'%\S+|[§&].|\$\([^)]*\)', '', uk)) and not re.search('[а-яіїєґ]', uk, re.I)


def esc(s):
    return s.replace('\\', '\\\\').replace('\n', '\\n').replace('\t', '\\t').replace('\r', '')


cr, cont, cap = scan(CRAFT), scan(CONT), scan(CAP)
for src, root in ((cap, CAP + '/resourcepacks/Capitalism_UA'), (cont, CONT + '/resourcepacks/Continuum_UA')):
    for f in glob.glob(root + '/assets/*/lang/uk_ua.json'):
        ns = f.replace('\\', '/').split('/')[-3]
        src.setdefault(ns, {}).setdefault('uk_ua', {}).update(json.load(open(f, encoding='utf-8')))

votes = collections.defaultdict(collections.Counter)
same = {}  # (ns, key, en) -> uk: той самий рядок того самого мода в іншій збірці — точніше за голосування
for w, src in ((3, cr), (2, cont), (1, cap)):
    for ns, L in src.items():
        en, uk = L.get('en_us', {}), L.get('uk_ua', {})
        for k, v in uk.items():
            if isinstance(v, str) and v.strip() and isinstance(en.get(k), str) and en[k] != v and not fake_uk(en[k], v):
                votes[en[k]][v] += w
                same.setdefault((ns, k, en[k]), v)
reuse = {e: c.most_common(1)[0][0] for e, c in votes.items()}

todo, prio = {}, {}
for ns, L in cr.items():
    en, uk = L.get('en_us', {}), L.get('uk_ua', {})
    for k, v in en.items():
        if not isinstance(v, str) or not re.search('[A-Za-z]', v) or re.fullmatch(r'[IVXLCDM]+', v.strip()):
            continue
        if isinstance(uk.get(k), str) and uk[k].strip() and not fake_uk(v, uk[k]):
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

exact = {}
for ns, d in todo.items():
    for k, v in d.items():
        if (ns, k, v) in same:
            exact.setdefault(ns, {})[k] = same[ns, k, v]
json.dump(exact, open(os.path.join(W, 'exact.json'), 'w', encoding='utf-8'), ensure_ascii=False)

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
nsn = collections.Counter(ns for ns, d in todo.items() for v in set(d.values()) if v not in reuse)
print('найбільші моди:', nsn.most_common(60))
