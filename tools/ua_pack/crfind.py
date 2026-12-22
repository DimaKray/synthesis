"""Craftoria: як уже перекладено термін. python crfind.py "regex" [N] — короткі рядки «англ => укр» із ресурспака й модів збірки."""
import glob, json, os, re, sys, zipfile
H = os.path.dirname(os.path.abspath(__file__)); C = H + '/crwork/find.json'
MODS = 'C:/Users/dimak/Craftoria/client/mods/*.jar'
PACK = 'C:/Users/dimak/curseforge/minecraft/Instances/Craftoria/resourcepacks/Craftoria_UA/assets/*/lang/uk_ua.json'
if not os.path.exists(C):
    en, uk = {}, {}
    for j in glob.glob(MODS):
        try: z = zipfile.ZipFile(j)
        except Exception: continue
        for n in z.namelist():
            m = re.fullmatch(r'assets/([^/]+)/lang/(en_us|uk_ua)\.json', n)
            if m:
                try: (en if m[2] == 'en_us' else uk).setdefault(m[1], {}).update(json.loads(z.read(n).decode('utf-8-sig'), strict=False))
                except Exception: pass
    for f in glob.glob(PACK): uk.setdefault(f.replace('\\', '/').split('/')[-3], {}).update(json.load(open(f, encoding='utf-8')))
    r = {}
    for ns, d in en.items():
        for k, v in d.items():
            u = uk.get(ns, {}).get(k)
            if isinstance(v, str) and isinstance(u, str) and len(v) < 60 and u != v: r.setdefault(v, u)
    json.dump(r, open(C, 'w', encoding='utf-8'), ensure_ascii=False)
r = json.load(open(C, encoding='utf-8')); n = int(sys.argv[2]) if len(sys.argv) > 2 else 60
for i, (a, b) in enumerate(sorted(((a, b) for a, b in r.items() if re.search(sys.argv[1], a)), key=lambda x: len(x[0]))):
    if i >= n: break
    print(a, '=>', b)
