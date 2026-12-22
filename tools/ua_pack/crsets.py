"""Craftoria: набори броні «Власник + частина» («Seraph Leggings») → «Поножі серафима». Пише crwork/t_sets.txt.
Рядки crwork/sets.tsv: «англійський початок<TAB>родовий відмінок»."""
import json, os
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'crwork')
ids = json.load(open(W + '/ids.json', encoding='utf-8'))
P = dict(l.split('=') for l in """Helmet=Шолом
helmet=Шолом
Chestplate=Нагрудник
Leggings=Поножі
Boots=Чоботи
Hood=Каптур
Mask=Маска
Hat=Капелюх
Crown=Корона
Robes=Мантія
Robe=Мантія
Visor=Забрало
Breastplate=Кіраса
Tracers=Черевики
Horns=Роги
Hair=Волосся
Uniform=Форма
Dress=Сукня
Socks=Панчохи
Jacket=Куртка
Pants=Штани
Suit=Костюм
Cape=Плащ
Cloak=Плащ
Headgear=Головний убір
Gown=Вбрання
Skirt=Спідниця
Poncho=Пончо
Skull=Череп
Pauldrons=Наплічники
Shackles=Кайдани
Scale Mail=Луската кольчуга
Kneepads=Наколінники
Treads=Черевики
Armor=Броня
Blindfold=Пов'язка
Greaves=Поножі
Vest=Жилет
Circlet=Вінець
Tunic=Туніка
Wizard Hat=Капелюх чарівника""".split('\n'))
out = []
for l in open(W + '/sets.tsv', encoding='utf-8'):
    if '\t' in l:
        a, g = l.rstrip('\n').split('\t')
        out += [f'{ids[a + " " + p]}\t{u} {g}' for p, u in P.items() if a + ' ' + p in ids]
open(W + '/t_sets.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n'); print('набори:', len(out))
