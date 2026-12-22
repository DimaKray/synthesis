"""Craftoria: шаблони для назв, що повторюються в кольорах і породах дерева.
  python cr_templates.py list  — записує crwork/tpl_todo.txt (шаблони без перекладу, «{X} Concrete Slab»)
  python cr_templates.py       — читає crwork/tpl.txt («шаблон\\tпереклад») і генерує crwork/t_tpl.txt
У перекладі прикметник підставляється так: {m} {f} {n} {p} — називний (чол./жін./сер./мн.),
{gm} {gf} {gp} — родовий (чол.-сер./жін./мн.). Напр. «Плита з {gm} бетону» → «Плита з чорного бетону»."""
import collections
import glob
import json
import os
import re
import sys

W = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'crwork')


def adj(stem, soft=False):
    if soft:  # синій
        return dict(m=stem + 'ій', f=stem + 'я', n=stem + 'є', p=stem + 'і', gm=stem + 'ього', gf=stem + 'ьої', gp=stem + 'іх')
    return dict(m=stem + 'ий', f=stem + 'а', n=stem + 'е', p=stem + 'і', gm=stem + 'ого', gf=stem + 'ої', gp=stem + 'их')


FAM = {
    'color': {'Light Blue': adj('блакитн'), 'Light Gray': adj('світло-сір'), 'White': adj('біл'), 'Orange': adj('помаранчев'),
              'Magenta': adj('пурпуров'), 'Yellow': adj('жовт'), 'Lime': adj('лаймов'), 'Pink': adj('рожев'), 'Gray': adj('сір'),
              'Cyan': adj('бірюзов'), 'Purple': adj('фіолетов'), 'Blue': adj('син', True), 'Brown': adj('коричнев'),
              'Green': adj('зелен'), 'Red': adj('червон'), 'Black': adj('чорн')},
    'wood': {'Dark Oak': adj('темнодубов'), 'Pale Oak': adj('блідодубов'), 'Oak': adj('дубов'), 'Spruce': adj('ялинов'),
             'Birch': adj('березов'), 'Jungle': adj('тропічн'), 'Acacia': adj('акацієв'), 'Mangrove': adj('мангров'),
             'Cherry': adj('вишнев'), 'Bamboo': adj('бамбуков'), 'Crimson': adj('багрян'), 'Warped': adj('химерн'),
             'Archwood': adj('чародеревн'), 'Azalea': adj('азалієв')},
    'es': {'Lunar': adj('місячн'), 'Northland': adj('північн'), 'Banyin': adj('баньїнов'), 'Scarlet': adj('кармінов'), 'Torreya': adj('торреєв'),
           'Jinglestem': adj('дзвінкостеблов'), 'Cradlewood': adj('колискодеревн'),
           'Aethersent': adj('ефіросланн'), 'Thermal Springstone': adj('термоджерельн'), 'Glacite': adj('гляцитов'), 'Starlit Diamond': adj('зоряно-алмазн'),
           'Deepsilver': adj('глибосрібн'), 'Unrealium': adj('унреалієв'), 'Malarite': adj('маларитов'), 'Amaramber': adj('амарбурштинов'),
           'Starfire': adj('зоряно-вогнян'), 'Flowglaze': adj('текучоглазуров'), 'Golem Steel': adj('големосталев'), 'Thioquartz': adj('тіокварцов'),
           'Saltpeter': adj('селітров'), 'Starcore': adj('зореядерн'), 'Arisian': adj('арісіанськ'), 'Embur': adj('ембурськ'), 'Pendorite': adj('пендоритов'), 'Sythian': adj('ситіанськ'), 'Bronchus': adj('бронхов')},
    'piet': {'Beige': adj('бежев'), 'Hazel': adj('горіхов'), 'Ivory': adj('кремов'), 'Jet': adj('смолян'), 'Marlot': adj('винн'),
             'Ochre': adj('вохрян'), 'Umber': adj('умбров'), 'Verdant': adj('смарагдово-зелен')},
    'mat': {'Red Sandstone': adj('червонопісковиков'), 'Sandstone': adj('пісковиков'), 'Cobbled Deepslate': adj('кругляково-глибосланцев'),
            'Deepslate': adj('глибосланцев'), 'Mossy Cobblestone': adj('замшіло-кругляков'), 'Cobblestone': adj('кругляков'),
            'Andesite': adj('андезитов'), 'Diorite': adj('діоритов'), 'Granite': adj('гранітн'), 'Tuff': adj('туфов'), 'Calcite': adj('кальцитов'),
            'Basalt': adj('базальтов'), 'Blackstone': adj('чорнокам\'ян'), 'Dark Prismarine': adj('темно-призмаринов'), 'Prismarine': adj('призмаринов'),
            'Quartz': adj('кварцов'), 'Purpur': adj('пурпуров'), 'Obsidian': adj('обсидіанов'), 'Amethyst': adj('аметистов'),
            'Netherite': adj('незеритов'), 'Diamond': adj('алмазн'), 'Emerald': adj('смарагдов'), 'Golden': adj('золот'), 'Gold': adj('золот'),
            'Iron': adj('залізн'), 'Copper': adj('мідн'), 'Lapis': adj('лазуритов'), 'Leather': adj('шкірян'), 'Wooden': adj('дерев\'ян'),
            'Stone': adj('кам\'ян'), 'Bronze': adj('бронзов'), 'Steel': adj('сталев'), 'Tin': adj('олов\'ян'), 'Silver': adj('срібн'),
            'Lead': adj('свинцев'), 'Nickel': adj('нікелев'), 'Osmium': adj('осмієв'), 'Uranium': adj('уранов'), 'Brass': adj('латунн'), 'Zinc': adj('цинков'),
            'Topaz': adj('топазов'), 'Citrine': adj('цитринов'), 'Onyx': adj('оніксов'), 'Bone': adj('кістян'), 'Glass': adj('склян')},
}


def load_left():
    ids = json.load(open(os.path.join(W, 'ids.json'), encoding='utf-8'))
    done = set()
    for f in glob.glob(os.path.join(W, 't_*.txt')):
        if f.endswith('t_tpl.txt'):
            continue
        for line in open(f, encoding='utf-8'):
            if '\t' in line:
                done.add(int(line.split('\t', 1)[0]))
    return ids, [e for e, i in ids.items() if i not in done]


def families(left):
    out = {}  # template -> [(en, fam, word)]
    for fam, words in FAM.items():
        rests = collections.defaultdict(list)
        for e in left:
            if '%' in e:
                continue
            for w in words:  # довші слова першими (Light Blue раніше Blue)
                m = re.search(r'(?<![\w-])' + w + r'(?![\w-])', e)
                if m:
                    rests[e[:m.start()] + '{X}' + e[m.end():]].append((e, fam, w))
                    break
        for r, v in rests.items():
            if len(v) >= ({'mat': 4, 'es': 1}.get(fam, 3)) and r not in out:
                out[r] = v
    return out


ids, left = load_left()
fams = families(left)
if len(sys.argv) > 1 and sys.argv[1] == 'list':
    have = {}
    if os.path.exists(os.path.join(W, 'tpl.txt')):
        have = dict(l.rstrip('\n').split('\t', 1) for l in open(os.path.join(W, 'tpl.txt'), encoding='utf-8') if '\t' in l)
    todo = [r for r in sorted(fams, key=lambda r: (fams[r][0][1], r.lower())) if r not in have]
    open(os.path.join(W, 'tpl_todo.txt'), 'w', encoding='utf-8').write(''.join(f'{r}\t{fams[r][0][1]}\n' for r in todo))
    print('шаблонів без перекладу:', len(todo), '| рядків у них:', sum(len(fams[r]) for r in todo))
    sys.exit()

tpl = dict(l.rstrip('\n').split('\t', 1) for l in open(os.path.join(W, 'tpl.txt'), encoding='utf-8') if '\t' in l)
lines = []
for en in left:  # будь-яка сім'я, навіть якщо в серії лише одна назва
    for fam, words in FAM.items():
        w = next((w for w in words if re.search(r'(?<![\w-])' + w + r'(?![\w-])', en)), None)
        r = w and re.sub(r'(?<![\w-])' + w + r'(?![\w-])', '{X}', en, count=1)
        if r in tpl:
            forms = FAM[fam][w]
            text = re.sub(r'\{(m|f|n|p|gm|gf|gp)\}', lambda m: forms[m.group(1)], tpl[r])
            lines.append(f'{ids[en]}\t{text[0].upper() + text[1:]}')
            break
open(os.path.join(W, 't_tpl.txt'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print('згенеровано за шаблонами:', len(lines))
