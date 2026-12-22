"""Craftoria: серії, що різняться лише числами («Tier 1…9»), розгортає з одного перекладеного рядка → crwork/t_num.txt."""
import glob, json, os, re
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'crwork')
ids = json.load(open(W + '/ids.json', encoding='utf-8'))
by = {v: k for k, v in ids.items()}
N = re.compile(r'(?<![%§\d$])\d+(?![\d$])')
tr = {}
for f in sorted(glob.glob(W + '/t_*.txt')):
    if not f.endswith('t_num.txt'):
        for l in open(f, encoding='utf-8'):
            if '\t' in l:
                i, t = l.rstrip('\n').split('\t', 1); tr[int(i)] = t
pat = {}
for i, t in tr.items():
    e = by[i]; n = N.findall(e)
    if n and len(set(n)) == len(n) and sorted(N.findall(t)) == sorted(n):
        pat.setdefault(N.sub('#', e), (n, t))
out = []
for e, i in ids.items():
    p = N.sub('#', e)
    if i not in tr and p in pat:
        n0, t = pat[p]; m = dict(zip(n0, N.findall(e)))
        if all(k in m for k in N.findall(t)):
            out.append(f'{i}\t' + N.sub(lambda x: m[x[0]], t))
open(W + '/t_num.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
print('розгорнуто за числами:', len(out))
