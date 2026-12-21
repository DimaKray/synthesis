import sys
sys.path.insert(0, sys.argv[1])
from chip_mat import MAT, SUF
ST = {
'Tiled':'плитковий','Tiny Layered':'дрібні шари','Engraved':'гравійований','Stacked':'складений','Inlayed':'інкрустований','Thick Inlayed':'товста інкрустація',
'Smooth':'гладкий','Carved':'різьблений','Cracked':'тріснутий','Ornate':'оздоблений','Angry':'сердитий','Bordered':'з облямівкою','Brick Bordered':'цегляна облямівка',
'Creeper':'кріпер','Curly':'кучерявий','Cut Blank':'різаний порожній','Duh':'«ну й ну»','Etched':'витравлений','Fine':'тонкий','Glad':'радісний','Massive':'масивний',
'Overlapping':'внахльост','Sad':'сумний','Simple':'простий','Smoothed Double Inlayed':'гладка подвійна інкрустація','Spider':'павук','Tiled Bordered':'плитка з облямівкою',
'Tiny':'дрібний','Unamused':'незадоволений','Vertical Cut':'вертикальний різаний','Vertical Disordered':'вертикальний безладний','Crying':'плачучий','Edged':'з кантом',
'Inscribed':'з написом','Polished':'полірований','Prismal':'призматичний','Smooth Ringed':'гладкі кільця','Blank':'порожній','Cut':'різаний','Offset':'зміщений',
'Cracked Disordered':'тріснутий безладний','Pillar':'колонний','Rough':'грубий','Rounded':'заокруглений','Runic Carved':'рунічне різьблення','Sanded':'шліфований',
'Tiny Brick Bordered':'дрібна цегляна облямівка','Checkered':'шаховий','Cobbled':'брукований','Cracked Flat':'тріснутий плаский','Flat':'плаский','Loded':'жильний',
'Smooth Inlayed':'гладка інкрустація','Spiraled':'спіральний','Trodden':'стоптаний','Eroded':'розмитий','Small':'малий','Weathered':'вивітрений','Layed':'покладений',
'Reinforced':'укріплений','Fancy':'вишуканий','Layered':'шаруватий','Ancient':'стародавній','Chipped':'щербатий','Plated':'обшитий','Sheet':'листовий','Shuttered':'з віконницями',
'Ancient Waxed':'стародавній вощений','Chipped Waxed':'щербатий вощений','Chiseled':'різьблений','Crunched':'зім\'ятий','Diamond':'ромбовий','Embossed':'тиснений',
'Embossed Waxed':'тиснений вощений','Engraved Waxed':'гравійований вощений','Layered Waxed':'шаруватий вощений','Plated Waxed':'обшитий вощений','Pressed':'пресований',
'Pressed Waxed':'пресований вощений','Reinforced Waxed':'укріплений вощений','Sheet Waxed':'листовий вощений','Shuttered Waxed':'з віконницями, вощений','Spiral':'спіраль',
'Stacked Waxed':'складений вощений','Waxed':'вощений','Angled':'кутовий','Arrow':'стрілка','Broken':'зламаний','Button':'кнопка','Centered':'центрований',
'Double Inlayed':'подвійна інкрустація','Double':'подвійний','Eye':'око','Fancy Chiseled':'вишукане різьблення','Hard':'твердий','Heart':'серце','Hived':'стільниковий',
'Horned':'рогатий','Keyhole':'замкова щілина','Large':'великий','Large Tiled':'велика плитка','Leaning':'похилий','Loreful':'легендарний','Mini Tiled':'міні-плитка',
'Pancake':'млинець','Panelled':'панельний','Placed':'викладений','Quad':'чотиричастинний','Rough Panelled':'грубий панельний','Rune':'руна','Scaly':'лускатий',
'Shimmering':'мерехтливий','Sigil':'знак','Star':'зірка','Symbol':'символ','Symbolic':'символічний','Bulbed':'з цибулинами','Crossed':'перехрещений','Ring':'кільце','Special':'особливий',
}
out = []
for l in open(sys.argv[1] + '/rest.txt', encoding='utf-8'):
    if '\t' not in l: continue
    i, t = l.rstrip('\n').split('\t', 1)
    w = t.split(); best = None
    for a in range(len(w)):
        for b in range(a + 1, len(w) + 1):
            m = ' '.join(w[a:b]); s = ' '.join(w[b:])
            if m in MAT and (s == '' or s in SUF):
                if best is None: best = (a, b)
        if best: break
    if not best or best[0] == 0: continue
    p = ' '.join(w[:best[0]])
    if p not in ST: continue
    m = MAT[' '.join(w[best[0]:best[1]])]; s = ' '.join(w[best[1]:])
    out.append('%s\t%s%s — «%s»' % (i, m, (', ' + SUF[s]) if s else '', ST[p]))
open(sys.argv[2], 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print(len(out))
