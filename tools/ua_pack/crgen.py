"""Craftoria: показує ще не перекладені рядки «id\tтекст».
  python crgen.py stat            — скільки лишилось, за модами
  python crgen.py ns <мод> [N]    — рядки одного мода (унікальні), перші N
  python crgen.py words           — часті кінцівки назв (для шаблонів)"""
import collections, glob, json, os, re, sys
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'crwork')
L = lambda n: json.load(open(os.path.join(W, n), encoding='utf-8'))
todo, ids = L('todo.json'), L('ids.json')
done = {int(l.split('\t', 1)[0]) for f in glob.glob(W + '/t_*.txt') for l in open(f, encoding='utf-8') if '\t' in l}
left = {e: i for e, i in ids.items() if i not in done}
esc = lambda s: s.replace('\\', '\\\\').replace('\n', '\\n').replace('\t', '\\t').replace('\r', '')
cmd = sys.argv[1]
if cmd == 'stat':
    c = collections.Counter(); n = collections.Counter()
    for ns, d in todo.items():
        for v in set(d.values()):
            if v in left: c[ns] += len(v); n[ns] += 1
    print('лишилось', len(left), 'символів', sum(map(len, left)))
    print(' '.join(f'{k}:{n[k]}/{v//1000}k' for k, v in c.most_common()))
elif cmd == 'ns':
    seen = set(); pats = set(); N = re.compile(r'(?<![%§\d$])\d+(?![\d$])'); lim = int(sys.argv[3]) if len(sys.argv) > 3 else 10**9
    for ns in sys.argv[2].split(','):
        for v in todo[ns].values():
            p = N.sub('#', v)
            if v in left and v not in seen and p not in pats and len(seen) < lim:
                seen.add(v)
                if p != v: pats.add(p)  # решту серії розгорне crexpand.py
                print(f'{left[v]}\t{esc(v)}')
elif cmd == 'words':
    c = collections.Counter(); ex = {}
    for e in left:
        w = e.split()
        if 2 <= len(w) <= 7:
            for k in range(1, min(4, len(w))):
                s = ' '.join(w[-k:]); c[s] += 1; ex[s] = e
    for s, k in c.most_common(int(sys.argv[2])): print(k, s, '|', ex[s])
