# Завантажує файли FTB-збірки за маніфестом API FTB. Аргументи: manifest.json тека side(server|client)
import json, sys, os, hashlib, urllib.request, concurrent.futures as cf
man, root, side = sys.argv[1], sys.argv[2], sys.argv[3]
d = json.load(open(man, encoding='utf-8'))
files = [f for f in d['files'] if not (side == 'server' and f.get('clientonly')) and not (side == 'client' and f.get('serveronly'))]
def get(f):
    p = os.path.normpath(os.path.join(root, f['path'], f['name']))
    if not p.startswith(os.path.normpath(root)):
        return 'BAD PATH ' + p
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if os.path.exists(p) and f.get('sha1') and hashlib.sha1(open(p, 'rb').read()).hexdigest() == f['sha1']:
        return None
    for _ in range(3):
        try:
            req = urllib.request.Request(f['url'], headers={'User-Agent': 'modpack-installer'})
            b = urllib.request.urlopen(req, timeout=120).read()
            if f.get('sha1') and hashlib.sha1(b).hexdigest() != f['sha1']:
                continue
            open(p, 'wb').write(b)
            return None
        except Exception as e:
            err = str(e)
    return 'FAIL ' + f['path'] + f['name']
with cf.ThreadPoolExecutor(12) as ex:
    errs = [r for r in ex.map(get, files) if r]
print(side, 'files', len(files), 'errors', len(errs))
for e in errs[:20]: print(e)
