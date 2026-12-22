"""Craftoria: «X Stairs/Slab/Wall…», де X уже перекладено, → «Переклад X: сходи». Пише crwork/t_suf.txt.
Запускати повторно після нових перекладів — підхоплює нові основи."""
import glob, json, os
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'crwork')
L = lambda n: json.load(open(os.path.join(W, n), encoding='utf-8'))
ids, tr = L('ids.json'), L('reuse.json')
by = {v: k for k, v in ids.items()}
done = set()
for f in sorted(glob.glob(W + '/t_*.txt')):
    if f.endswith('t_suf.txt'):
        continue
    for l in open(f, encoding='utf-8'):
        if '\t' in l:
            i, t = l.rstrip('\n').split('\t', 1)
            tr[by[int(i)]] = t; done.add(int(i))
SUF = {'Stairs': 'сходи', 'Slab': 'плита', 'Wall': 'стіна', 'Fence': 'паркан', 'Fence Gate': 'хвіртка', 'Button': 'кнопка',
       'Pressure Plate': 'натискна плита', 'Trapdoor': 'люк', 'Vertical Slab': 'вертикальна плита', 'Pillar': 'колона', 'Pane': 'панель'}
PRE = {'Spawn Egg': 'Яйце виклику', 'Material': 'Матеріал'}
out, miss = [], {}
for e, i in ids.items():
    if i in done or '%' in e:
        continue
    pre = next(((s, u) for s, u in PRE.items() if e.endswith(' ' + s)), None)
    if pre:
        b = e[:-len(pre[0]) - 1]
        if b in tr: out.append(f'{i}\t{pre[1]}: {tr[b][0].lower() + tr[b][1:]}'); continue
    for s, u in SUF.items():
        if e.endswith(' ' + s):
            b = e[:-len(s) - 1]
            t = next((tr[x] for x in (b, b + 's', b + ' Block', 'Block of ' + b, b + ' Planks') if x in tr), None)
            if t and ' ' not in t and t.endswith(('ий', 'ій')): t = None  # «Місячний: паркан» — основа-прикметник
            if t: out.append(f'{i}\t{t}: {u}')
            else: miss.setdefault(b, []).append(s)
            break
open(W + '/t_suf.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
print('згенеровано', len(out), 'основ без перекладу', len(miss))
print('; '.join(f'{b}' for b in sorted(miss)))
