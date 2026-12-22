"""Ванільні українські назви: python crvan.py "regex по англ." [N]"""
import json, re, sys, zipfile, glob, os
A = 'C:/Users/dimak/curseforge/minecraft/Install/'
C = os.path.dirname(os.path.abspath(__file__)) + '/crwork/van.json'
if not os.path.exists(C):
    h = json.load(open(A + 'assets/indexes/17.json'))['objects']['minecraft/lang/uk_ua.json']['hash']
    uk = json.load(open(A + 'assets/objects/%s/%s' % (h[:2], h), encoding='utf-8'))
    en = json.loads(zipfile.ZipFile(A + 'versions/1.21.1/1.21.1.jar').read('assets/minecraft/lang/en_us.json'))
    json.dump({v: uk[k] for k, v in en.items() if k in uk}, open(C, 'w', encoding='utf-8'), ensure_ascii=False)
d = json.load(open(C, encoding='utf-8'))
r = [(a, b) for a, b in d.items() if re.search(sys.argv[1], a)]
for a, b in sorted(r, key=lambda x: len(x[0]))[:int(sys.argv[2]) if len(sys.argv) > 2 else 60]: print(a, '=>', b)
