import sys, re
sys.path.insert(0, sys.argv[1])
from chip_mat import MAT, SUF
SUF2 = dict(SUF); SUF2['Pointed Dripstone'] = 'загострений натічник'; SUF2['Gravel'] = 'гравій'; SUF2['Crafting Pattern'] = 'візерунок крафту'
N = {'Synth Alloy':'Синтетичний сплав','Lab Link':'Лабораторна ланка','Iron Slate':'Залізний шифер','Amber Core':'Бурштинове ядро','Tank':'Бак',
'Forge Copper':'Кована мідь','Luxe Iron':'Розкішне залізо','Luxe Gold':'Розкішне золото','Luxe Diamond':'Розкішний алмаз','Luxe Copper':'Розкішна мідь',
'Reactor':'Реактор','Metal Zone Rusty Iron':'Металева зона: іржаве залізо','Metal Zone Oxidized Copper':'Металева зона: окиснена мідь',
'Metal Zone Iron':'Металева зона: залізо','Metal Zone Copper':'Металева зона: мідь','Eclipse':'Затемнення','Crimson Slate':'Багряний шифер',
'Lair Stain':'Лігво: пляма','Lair Husk':'Лігво: оболонка','Lair Flesh':'Лігво: плоть','Lair Decay':'Лігво: гниль','Lair Blood':'Лігво: кров',
'Gold Frame Platform':'Платформа в золотій рамці','Diamond Frame Platform':'Платформа в алмазній рамці','Iron Slate: Redstone':'Залізний шифер: редстоун',
'Cyber Light Secret':'Кібер-світло: секрет','Reed':'Очерет','Mint':"М'ята",'Fort':'Форт','Polished Stone':'Полірований камінь','Sync':'Синхро'}
for k in ['Kryp','Korp','Lave','Zane','Vena','Vect','Jelt','Iszm','Cray','Bitt','Azur','Armz','Ztyl','Zoea']: N[k] = k
rx = re.compile(r'^(.+?) (\d+|Base)( \[Pillar\]| \(CTM\))?$')
out = []
for l in open(sys.argv[1] + '/rest.txt', encoding='utf-8'):
    if '\t' not in l: continue
    i, t = l.rstrip('\n').split('\t', 1)
    m = rx.match(t)
    if m and m.group(1) in N:
        num = 'основа' if m.group(2) == 'Base' else m.group(2)
        tail = {' [Pillar]': ' [колона]', ' (CTM)': ' (CTM)', None: ''}[m.group(3)]
        out.append('%s\t%s %s%s' % (i, N[m.group(1)], num, tail)); continue
    w = t.split()
    for b in range(len(w) - 1, 0, -1):
        mm = ' '.join(w[:b]); s = ' '.join(w[b:])
        if mm in MAT and s in SUF2:
            out.append('%s\t%s, %s' % (i, MAT[mm], SUF2[s])); break
open(sys.argv[2], 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print(len(out))
